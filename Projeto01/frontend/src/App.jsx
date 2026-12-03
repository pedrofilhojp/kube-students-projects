import { useEffect, useState } from 'react'

// "??" (e não "||"): VITE_API_URL vazio é válido e faz o app chamar /api no
// mesmo domínio do frontend (uso com Ingress no Kubernetes).
const API_URL = (import.meta.env.VITE_API_URL ?? "http://localhost:5000").replace(/\/+$/, "")
const TEXTO_MAX = 200

async function requisicao(caminho, opcoes) {
  const res = await fetch(`${API_URL}${caminho}`, opcoes)
  const dados = await res.json().catch(() => null)
  if (!res.ok) {
    throw new Error(dados?.erro || `Erro ${res.status} ao acessar a API`)
  }
  return dados
}

function App() {
  const [mensagens, setMensagens] = useState([])
  const [novaMensagem, setNovaMensagem] = useState("")
  const [erro, setErro] = useState("")
  const [enviando, setEnviando] = useState(false)

  const carregarMensagens = () => {
    return requisicao("/api/mensagens")
      .then((dados) => {
        setMensagens(dados)
        setErro("")
      })
      .catch((e) => setErro(`Não foi possível carregar as mensagens: ${e.message}`))
  }

  const enviarMensagem = (e) => {
    e.preventDefault()
    const texto = novaMensagem.trim()
    if (!texto) return

    setEnviando(true)
    requisicao("/api/mensagens", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ texto })
    })
      .then(() => {
        setNovaMensagem("")
        return carregarMensagens()
      })
      .catch((e) => setErro(`Não foi possível enviar a mensagem: ${e.message}`))
      .finally(() => setEnviando(false))
  }

  useEffect(() => {
    carregarMensagens()
  }, [])

  return (
    <div className="p-4">
      <h1 className="text-2xl font-bold mb-4">Sistema de Mensagens - IFPB</h1>

      <form onSubmit={enviarMensagem}>
        <input
          className="border px-2 py-1 mr-2"
          value={novaMensagem}
          onChange={(e) => setNovaMensagem(e.target.value)}
          placeholder="Digite uma mensagem"
          maxLength={TEXTO_MAX}
        />
        <button
          type="submit"
          className="bg-blue-500 text-white px-4 py-1"
          disabled={enviando || !novaMensagem.trim()}
        >
          {enviando ? "Enviando..." : "Enviar"}
        </button>
      </form>

      {erro && <p className="mt-2 text-red-600" role="alert">{erro}</p>}

      <ul className="mt-4">
        {mensagens.map((m) => (
          <li key={m.id} className="mb-1 border-b">{m.texto}</li>
        ))}
      </ul>
    </div>
  )
}

export default App
