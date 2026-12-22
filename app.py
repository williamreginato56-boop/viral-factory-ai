
import os
from flask import Flask, request, render_template_string
from openai import OpenAI

app = Flask(__name__)

PAGINA = """
<!DOCTYPE html>
<html lang="pt-br">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>VIRAL FACTORY AI</title>
<style>
body { background:#10131c; color:white; font-family:Arial;
padding:25px; max-width:650px; margin:auto; }
h1 { color:#7c8cff; }
input, select, button {
width:100%; padding:14px; margin:10px 0;
border-radius:9px; border:0; box-sizing:border-box;
}
button { background:#687cff; color:white; font-weight:bold; }
.resultado { background:#202637; padding:18px;
border-radius:10px; white-space:pre-wrap; line-height:1.6; }
</style>
</head>
<body>
<h1>VIRAL FACTORY AI</h1>
<p>Gerador inteligente de roteiros para YouTube Shorts.</p>
<form method="POST" action="/gerar">
<label>Assunto do vídeo</label>
<input name="tema" placeholder="Ex: Mistérios do oceano" required>
<label>Duração</label>
<select name="duracao">
<option>30 segundos</option>
<option selected>60 segundos</option>
<option>90 segundos</option>
</select>
<label>Estilo</label>
<select name="estilo">
<option>Curiosidades e mistérios</option>
<option>Histórias surpreendentes</option>
<option>Ciência e tecnologia</option>
<option>Fatos desconhecidos</option>
<option>Entretenimento e humor</option>
</select>
<button type="submit">GERAR ROTEIRO</button>
</form>
{% if resultado %}
<h2>Seu roteiro</h2>
<div class="resultado">{{ resultado }}</div>
{% endif %}
{% if erro %}
<p style="color:#ff8585">{{ erro }}</p>
{% endif %}
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(PAGINA)

@app.route("/gerar", methods=["POST"])
def gerar():
    tema = request.form.get("tema", "").strip()[:300]
    duracao = request.form.get("duracao", "60 segundos")
    estilo = request.form.get("estilo", "Curiosidades e mistérios")

    if not tema:
        return render_template_string(PAGINA, erro="Informe um assunto.")

    chave = os.getenv("OPENAI_API_KEY")
    if not chave:
        return render_template_string(
            PAGINA, erro="Configure a chave da API no Render."
        )

    try:
        cliente = OpenAI(api_key=chave)
        resposta = cliente.responses.create(
            model="gpt-6.3-astra",
            instructions=(
                "Você é roteirista profissional de YouTube Shorts. "
                "Crie conteúdo original, envolvente e factual. "
                "Não invente fatos. Organize em GANCHO, NARRAÇÃO, "
                "CENAS e CHAMADA PARA AÇÃO. Use linguagem natural."
            ),
            input=(
                f"Crie um roteiro de {duracao}, no estilo {estilo}, "
                f"sobre: {tema}. O gancho deve prender a atenção "
                "nos primeiros segundos."
            )
        )
        return render_template_string(
            PAGINA, resultado=resposta.output_text
        )
    except Exception:
        app.logger.exception("Erro ao gerar roteiro")
        return render_template_string(
            PAGINA, erro="Não foi possível gerar. Confira a configuração da API."
        )

@app.route("/health")
def health():
    return {"status": "ok"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=10000)
