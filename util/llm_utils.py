import re
import json
import ollama
import logging

from pathlib import Path
from types import MethodType


def insert_params(string, **kwargs):
    """Replace {{param}} placeholders in a string with provided values."""
    pattern = r"{{(.*?)}}"
    matches = re.findall(pattern, string)
    for match in matches:
        replacement = kwargs.get(match.strip())
        if replacement is not None:
            string = string.replace("{{" + match + "}}", str(replacement))
    return string


class AgentTemplate:
    """
    Loads a JSON template and drives a multi-turn Ollama chat.
    Supports {{param}} substitution in message content.
    """

    def __init__(self, template, **kwargs):
        self.instance = template
        self.messages = self.instance["messages"]
        self.stop = self.instance["options"].get("stop", None)
        process_response_fn = kwargs.get("process_response", lambda self, x: x)
        self.process_response = MethodType(process_response_fn, self)
        self.parameters = kwargs

    @classmethod
    def from_file(cls, template_file, **kwargs):
        with open(Path(template_file), "r") as f:
            template = json.load(f)
        return cls(template, **kwargs)

    def completion(self, **kwargs):
        self.parameters |= kwargs
        for item in self.messages:
            item["content"] = insert_params(item["content"], **self.parameters)
        return ollama.chat(**self.instance)

    def chat_turn(self, **kwargs):
        response = self.completion(**kwargs)
        message = response["message"]
        self.messages.append({"role": message.role, "content": message.content})
        logging.info(f"{message.role}: {message.content}")
        return response

    def _chat_generator(self):
        while True:
            response = self.chat_turn()
            response = self.process_response(response)

            if self.stop and any(
                token in response.message.content for token in self.stop
            ):
                return response.message.content

            user_input = yield response.message.content
            logging.info(f"User: {user_input}")
            self.messages.append({"role": "user", "content": user_input})

            if user_input and user_input.strip() == "/exit":
                break

    def start_chat(self):
        self.chat_generator = self._chat_generator()
        return next(self.chat_generator)

    def send(self, user_input):
        return self.chat_generator.send(user_input)
