"""
Service d'embedding local — 100% GRATUIT, aucun conflit de dépendances.
Utilise fastembed (léger, rapide, multilingue).

Usage : python embed_service/main.py
        → Tourne sur http://localhost:8000
"""

from http.server import HTTPServer, BaseHTTPRequestHandler
from fastembed import TextEmbedding
import json, os

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
VECTOR_DIM  = 384

print(f"\nChargement du modèle '{MODEL_NAME}'...")
print("(Premier lancement = téléchargement ~90MB, ensuite instantané)")
model = TextEmbedding(model_name=MODEL_NAME)
print("✅ Modèle prêt !\n")


class EmbedHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        if self.path != "/embed":
            self.send_response(404)
            self.end_headers()
            return

        length = int(self.headers.get("Content-Length", 0))
        body   = self.rfile.read(length)

        try:
            data   = json.loads(body)
            text   = data.get("text", "").strip()
            if not text:
                raise ValueError("Le champ 'text' est vide")

            # fastembed retourne un générateur — on prend le premier résultat
            vector = list(model.embed([text]))[0].tolist()
            result = json.dumps({"embedding": vector, "dim": len(vector)})

            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(result.encode())

        except Exception as e:
            error = json.dumps({"error": str(e)})
            self.send_response(400)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(error.encode())

    def log_message(self, format, *args):
        print(f"  [{self.address_string()}] {format % args}")


def main():
    port = int(os.getenv("EMBED_PORT", 8000))
    server = HTTPServer(("0.0.0.0", port), EmbedHandler)
    print(f"🚀 Embed Service lancé sur http://localhost:{port}")
    print(f"   Modèle : {MODEL_NAME} (dim={VECTOR_DIM})")
    print(f"   Endpoint : POST /embed  {{\"text\": \"ton texte\"}}\n")
    server.serve_forever()


if __name__ == "__main__":
    main()
