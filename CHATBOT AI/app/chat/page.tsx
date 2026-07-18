import { FinancialAdvisorChat } from "../../components/FinancialAdvisorChat";

export default function ChatPage() {
  const userId = "desktop-user";

  return (
    <main className="min-h-screen bg-slate-100 p-6">
      <div className="mx-auto max-w-3xl rounded-3xl bg-white p-8 shadow-xl">
        <h1 className="text-3xl font-bold text-slate-900">Asesor financiero de PrestaFast</h1>
        <p className="mt-3 text-slate-600">
          Usa este chat para recibir respuestas financieras simples y consejos sobre préstamos.
        </p>
        <div className="mt-8">
          <FinancialAdvisorChat userId={userId} />
        </div>
      </div>
    </main>
  );
}
