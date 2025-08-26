from flask import Flask, request, jsonify
import json
import os

app = Flask(__name__)

# ATENÇÃO: Esta é uma simulação de banco de dados.
# Em um ambiente serverless como o Vercel, esta variável não será persistente entre as requisições.
# A fila será apagada a cada nova chamada. Para persistência, você precisaria de um banco de dados externo.
# Exemplo: Vercel KV ou um banco de dados como o PostgreSQL.
_queue = []

def get_queue():
    global _queue
    return _queue

def save_queue(queue):
    global _queue
    _queue = queue

@app.route('/', methods=['POST'])
def process_message():
    event = request.get_json()
    message = event.get('message', {})
    user = event.get('user', {})
    username = user.get('displayName', 'Usuário Desconhecido')
    text = message.get('argumentText', '').strip()

    response_text = ""
    command = text.split()[0] if text else ""

    if command == '/filadeploy':
        queue = get_queue()
        if username in queue:
            position = queue.index(username) + 1
            response_text = f"{username}, você já está na fila. Sua posição atual é #{position}."
        else:
            queue.append(username)
            save_queue(queue)
            position = len(queue)
            response_text = f"Olá, {username}! Você entrou na fila de deploy na posição #{position}."
        return jsonify({"text": response_text})

    elif command == '/deployfeito':
        queue = get_queue()
        if not queue:
            return jsonify({"text": "A fila de deploy já está vazia."})
        if queue[0] != username:
            return jsonify({"text": f"Desculpe, {username}, mas você não é o primeiro na fila para usar este comando."})

        queue.pop(0)
        save_queue(queue)
        response_text = f"Parabéns, {username}! Você foi removido da fila."
        if queue:
            next_in_line = queue[0]
            response_text += f"\n\nAgora é a vez de @{next_in_line} fazer o deploy. 🎉"
        return jsonify({"text": response_text})

    elif command == '/verfila':
        queue = get_queue()
        if not queue:
            return jsonify({"text": "A fila de deploy está vazia no momento."})
        
        queue_list = "\n".join([f"#{i+1}: {user}" for i, user in enumerate(queue)])
        response_text = f"**Fila de Deploy:**\n{queue_list}"
        return jsonify({"text": response_text})

    else:
        return jsonify({"text": "Comando não reconhecido. Tente usar /filadeploy, /deployfeito ou /verfila."})

if __name__ == '__main__':
    app.run(debug=True)