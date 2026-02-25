import sys
import os
sys.path.append(os.path.dirname(__file__))

import gradio as gr
from router import route_and_respond

def chat(message, history):
    reply, _ = route_and_respond(message, history, {})
    return reply

demo = gr.ChatInterface(chat)

if __name__ == "__main__":
    demo.launch()