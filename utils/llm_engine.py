import ollama
import threading

class LLMEngine:
    def __init__(self, model_name="llama3"):
        self.model_name = model_name

    def generate_response(self, prompt, callback=None, stream=False):
        def worker():
            try:
                if stream:
                    response = ollama.chat(model=self.model_name, messages=[
                        {'role': 'user', 'content': prompt}
                    ], stream=True)
                    for chunk in response:
                        if callback:
                            callback(chunk['message']['content'], False)
                    if callback:
                        callback("", True) # Signal completion
                else:
                    response = ollama.chat(model=self.model_name, messages=[
                        {'role': 'user', 'content': prompt}
                    ])
                    result = response['message']['content']
                    if callback:
                        callback(result)
            except Exception as e:
                error_msg = f"Error connecting to Ollama: {e}\n\nPlease ensure Ollama is running (`ollama run {self.model_name}`)."
                if callback:
                    if stream:
                        callback(error_msg, True)
                    else:
                        callback(error_msg)
                    
        threading.Thread(target=worker, daemon=True).start()

llm = LLMEngine()
