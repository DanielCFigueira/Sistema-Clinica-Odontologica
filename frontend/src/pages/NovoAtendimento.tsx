import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../services/api';
import { getClinicaId } from '../lib/auth';
import { useToast } from '../components/ui/toast';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select } from '../components/ui/select';
import { Card, CardContent, CardHeader, CardTitle, CardDescription, CardFooter } from '../components/ui/card';
import { Plus, Calculator, CheckCircle2, Trash2, CreditCard, Banknote, QrCode } from 'lucide-react';

export default function NovoAtendimento() {
  const queryClient = useQueryClient();
  const clinicaId = getClinicaId();
  const { addToast } = useToast();

  // Estado do Atendimento
  const [pacienteId, setPacienteId] = useState('');
  const [observacoes, setObservacoes] = useState('');
  const [procedimentosAdd, setProcedimentosAdd] = useState<any[]>([]);

  // Estado dos selects
  const [procSelecionado, setProcSelecionado] = useState('');
  const [execSelecionado, setExecSelecionado] = useState('');
  const [vendSelecionado, setVendSelecionado] = useState('');

  // Estado do Pagamento
  const [formaPagamento, setFormaPagamento] = useState('debito'); // dinheiro, pix, debito, credito
  const [bandeira, setBandeira] = useState('visa');
  const [parcelas, setParcelas] = useState(1);
  const [modoFiado, setModoFiado] = useState(false);
  const [valorEntrada, setValorEntrada] = useState('');
  const [sucesso, setSucesso] = useState(false);

  // Queries
  const { data: pacientes } = useQuery({ queryKey: ['pacientes', clinicaId], queryFn: async () => (await api.get(`/cadastros/pacientes?clinica_id=${clinicaId}`)).data });
  const { data: procedimentos } = useQuery({ queryKey: ['procedimentos', clinicaId], queryFn: async () => (await api.get(`/cadastros/procedimentos?clinica_id=${clinicaId}`)).data });
  const { data: dentistas } = useQuery({ queryKey: ['dentistas', clinicaId], queryFn: async () => (await api.get(`/cadastros/dentistas?clinica_id=${clinicaId}`)).data });
  const { data: taxasAtivas } = useQuery({ queryKey: ['taxas', clinicaId], queryFn: async () => (await api.get(`/configuracoes/taxas?clinica_id=${clinicaId}`)).data });

  const valorTotalBruto = procedimentosAdd.reduce((acc, curr) => acc + curr.valor, 0);

  // Taxa aplicada
  const taxaAplicada = ['dinheiro', 'pix'].includes(formaPagamento)
    ? { taxa_percentual: '0' }
    : taxasAtivas?.find((t: any) => t.bandeira === bandeira && t.forma_pagamento === formaPagamento && t.parcelas === parcelas);

  const percentualTaxa = taxaAplicada ? parseFloat(taxaAplicada.taxa_percentual) : 0;
  const valorDesconto = ['dinheiro', 'pix'].includes(formaPagamento) ? 0 : valorTotalBruto * percentualTaxa;
  const valorLiquido = valorTotalBruto - valorDesconto;

  const valorPagoEfetivo = modoFiado && valorEntrada ? parseFloat(valorEntrada) : valorTotalBruto;
  const saldoPendente = Math.max(0, valorTotalBruto - valorPagoEfetivo);

  const handleAddProcedimento = () => {
    if (!procSelecionado || !execSelecionado) {
      addToast('Selecione o procedimento e o executor', 'error');
      return;
    }
    const pInfo = procedimentos.find((p: any) => p.id === parseInt(procSelecionado));
    const execInfo = dentistas.find((d: any) => d.id === parseInt(execSelecionado));
    const vendInfo = vendSelecionado ? dentistas.find((d: any) => d.id === parseInt(vendSelecionado)) : null;

    setProcedimentosAdd([...procedimentosAdd, {
      procedimento_id: parseInt(procSelecionado),
      procedimento_nome: pInfo.nome,
      valor: parseFloat(pInfo.valor_atual),
      dentista_executor_id: parseInt(execSelecionado),
      dentista_executor_nome: execInfo?.usuario?.nome || 'Executor',
      dentista_vendedor_id: vendSelecionado ? parseInt(vendSelecionado) : undefined,
      dentista_vendedor_nome: vendInfo?.usuario?.nome || 'Nenhum'
    }]);
    setProcSelecionado('');
    addToast('Procedimento adicionado');
  };

  const handleRemoveProcedimento = (index: number) => {
    setProcedimentosAdd(procedimentosAdd.filter((_, i) => i !== index));
    addToast('Procedimento removido', 'warning');
  };

  const criarAtendimento = useMutation({
    mutationFn: async () => {
      const { data: atendData } = await api.post('/atendimentos/', {
        clinica_id: clinicaId,
        paciente_id: parseInt(pacienteId),
        procedimentos: procedimentosAdd.map(p => ({
          procedimento_id: p.procedimento_id,
          dentista_executor_id: p.dentista_executor_id,
          dentista_vendedor_id: p.dentista_vendedor_id
        })),
        observacoes: observacoes || undefined
      });

      if (valorPagoEfetivo > 0) {
        await api.post(`/atendimentos/${atendData.id}/pagamentos`, {
          forma_pagamento: formaPagamento,
          bandeira: ['dinheiro', 'pix'].includes(formaPagamento) ? undefined : bandeira,
          parcelas: ['dinheiro', 'pix'].includes(formaPagamento) ? 1 : parcelas,
          valor: valorPagoEfetivo
        });
      }
    },
    onSuccess: () => {
      queryClient.invalidateQueries({queryKey: ['atendimentos']});
      setSucesso(true);
      setProcedimentosAdd([]);
      setPacienteId('');
      setObservacoes('');
      setValorEntrada('');
      setModoFiado(false);
      addToast('Atendimento concluído com sucesso!');
    },
    onError: (err: any) => {
      addToast(err.response?.data?.detail || 'Erro ao registrar atendimento', 'error');
    }
  });

  const handleFinalizar = () => {
    if (!pacienteId) return addToast('Selecione o paciente', 'error');
    if (procedimentosAdd.length === 0) return addToast('Adicione ao menos um procedimento', 'error');
    if (!['dinheiro', 'pix'].includes(formaPagamento) && !taxaAplicada) {
      return addToast('Combinação de taxa de cartão não configurada', 'error');
    }
    criarAtendimento.mutate();
  };

  if (sucesso) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] space-y-4 text-center">
        <div className="rounded-full bg-emerald-100 p-6 animate-bounce">
          <CheckCircle2 className="h-16 w-16 text-emerald-600" />
        </div>
        <h2 className="text-3xl font-bold text-gray-900">Atendimento Registrado!</h2>
        <p className="text-gray-500 max-w-md">
          Procedimentos e repasses registrados em snapshot com sucesso no banco de dados.
        </p>
        <Button onClick={() => setSucesso(false)} size="lg" className="mt-4">
          Novo Atendimento
        </Button>
      </div>
    );
  }

  return (
    <div className="max-w-6xl mx-auto space-y-6 pb-12">
      <div>
        <h2 className="text-2xl font-bold text-gray-900 tracking-tight">Novo Atendimento & Lançamento</h2>
        <p className="text-gray-500 text-sm">Registro de procedimentos, rateio de comissão e simulação de pagamento.</p>
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        {/* COLUNA ESQUERDA */}
        <div className="space-y-6">
          <Card>
            <CardHeader>
              <CardTitle className="text-base font-semibold">1. Paciente</CardTitle>
            </CardHeader>
            <CardContent className="space-y-3">
              <Select value={pacienteId} onChange={(e) => setPacienteId(e.target.value)}>
                <option value="">Selecione o Paciente...</option>
                {pacientes?.map((p: any) => (
                  <option key={p.id} value={p.id}>{p.nome} {p.cpf ? `(CPF: ${p.cpf})` : ''}</option>
                ))}
              </Select>
              <Input
                placeholder="Observações do atendimento (opcional)"
                value={observacoes}
                onChange={(e) => setObservacoes(e.target.value)}
              />
            </CardContent>
          </Card>

          <Card>
            <CardHeader>
              <CardTitle className="text-base font-semibold">2. Adicionar Procedimentos</CardTitle>
              <CardDescription>Indique o dentista executor (50%) e o vendedor (10%).</CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid gap-3 p-4 bg-gray-50 rounded-xl border border-gray-100">
                <div>
                  <label className="text-xs font-medium text-gray-600 mb-1 block">Procedimento</label>
                  <Select value={procSelecionado} onChange={(e) => setProcSelecionado(e.target.value)}>
                    <option value="">Escolher procedimento...</option>
                    {procedimentos?.filter((p: any) => p.ativo).map((p: any) => (
                      <option key={p.id} value={p.id}>{p.nome} — R$ {parseFloat(p.valor_atual).toFixed(2).replace('.', ',')}</option>
                    ))}
                  </Select>
                </div>
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="text-xs font-medium text-gray-600 mb-1 block">Dentista Executor</label>
                    <Select value={execSelecionado} onChange={(e) => setExecSelecionado(e.target.value)}>
                      <option value="">Executor...</option>
                      {dentistas?.map((d: any) => <option key={d.id} value={d.id}>{d.usuario.nome}</option>)}
                    </Select>
                  </div>
                  <div>
                    <label className="text-xs font-medium text-gray-600 mb-1 block">Vendedor (Opci.)</label>
                    <Select value={vendSelecionado} onChange={(e) => setVendSelecionado(e.target.value)}>
                      <option value="">Nenhum</option>
                      {dentistas?.map((d: any) => <option key={d.id} value={d.id}>{d.usuario.nome}</option>)}
                    </Select>
                  </div>
                </div>
                <Button variant="secondary" onClick={handleAddProcedimento} className="w-full mt-1">
                  <Plus className="mr-2 h-4 w-4" /> Adicionar Procedimento
                </Button>
              </div>

              {procedimentosAdd.length > 0 && (
                <div className="space-y-2">
                  <h4 className="text-xs font-semibold text-gray-500 uppercase tracking-wider">Itens do Atendimento:</h4>
                  {procedimentosAdd.map((item, idx) => (
                    <div key={idx} className="flex justify-between items-center p-3 bg-white border border-gray-200 rounded-xl text-sm">
                      <div>
                        <p className="font-semibold text-gray-900">{item.procedimento_nome}</p>
                        <p className="text-xs text-gray-500">Exec: {item.dentista_executor_nome} | Vend: {item.dentista_vendedor_nome}</p>
                      </div>
                      <div className="flex items-center gap-3">
                        <span className="font-bold text-gray-900">R$ {item.valor.toFixed(2).replace('.', ',')}</span>
                        <button onClick={() => handleRemoveProcedimento(idx)} className="text-red-500 hover:text-red-700">
                          <Trash2 className="h-4 w-4" />
                        </button>
                      </div>
                    </div>
                  ))}
                  <div className="flex justify-between items-center pt-2 font-bold text-gray-900 text-lg">
                    <span>Total Bruto:</span>
                    <span>R$ {valorTotalBruto.toFixed(2).replace('.', ',')}</span>
                  </div>
                </div>
              )}
            </CardContent>
          </Card>
        </div>

        {/* COLUNA DIREITA */}
        <div className="space-y-6">
          <Card className="border-brand-200 shadow-md">
            <CardHeader className="bg-brand-50/50 rounded-t-2xl border-b border-brand-100">
              <CardTitle className="text-brand-900 flex items-center gap-2 text-base">
                <Calculator className="h-5 w-5 text-brand-600" />
                3. Pagamento & Simulador de Taxas
              </CardTitle>
            </CardHeader>
            <CardContent className="pt-6 space-y-4">
              <div className="space-y-2">
                <label className="text-xs font-medium text-gray-600 block">Forma de Pagamento</label>
                <div className="grid grid-cols-4 gap-2">
                  {[
                    { id: 'dinheiro', label: 'Dinheiro', icon: Banknote },
                    { id: 'pix', label: 'PIX', icon: QrCode },
                    { id: 'debito', label: 'Débito', icon: CreditCard },
                    { id: 'credito', label: 'Crédito', icon: CreditCard },
                  ].map((m) => (
                    <button
                      key={m.id}
                      type="button"
                      onClick={() => setFormaPagamento(m.id)}
                      className={`flex flex-col items-center justify-center p-3 rounded-xl border text-xs font-medium transition-all ${
                        formaPagamento === m.id
                          ? 'border-brand-500 bg-brand-50 text-brand-700 font-bold'
                          : 'border-gray-200 hover:bg-gray-50 text-gray-600'
                      }`}
                    >
                      <m.icon className="h-4 w-4 mb-1" />
                      {m.label}
                    </button>
                  ))}
                </div>
              </div>

              {['debito', 'credito'].includes(formaPagamento) && (
                <div className="grid grid-cols-2 gap-3">
                  <div>
                    <label className="text-xs font-medium text-gray-600 block mb-1">Bandeira</label>
                    <Select value={bandeira} onChange={(e) => setBandeira(e.target.value)}>
                      <option value="visa">Visa</option>
                      <option value="master">Mastercard</option>
                      <option value="elo">Elo</option>
                      <option value="amex">Amex</option>
                    </Select>
                  </div>
                  <div>
                    <label className="text-xs font-medium text-gray-600 block mb-1">Parcelas</label>
                    <Input type="number" min="1" max="12" value={parcelas} onChange={(e) => setParcelas(parseInt(e.target.value) || 1)} />
                  </div>
                </div>
              )}

              {/* OPÇÃO ATENDIMENTO FIADO / PARCIAL */}
              <div className="p-3 bg-amber-50 border border-amber-200 rounded-xl space-y-2">
                <label className="flex items-center gap-2 cursor-pointer text-sm font-semibold text-amber-900">
                  <input
                    type="checkbox"
                    checked={modoFiado}
                    onChange={(e) => setModoFiado(e.target.checked)}
                    className="rounded text-amber-600 focus:ring-amber-500"
                  />
                  Atendimento Fiado / Pagamento Parcial
                </label>
                {modoFiado && (
                  <div className="pt-2">
                    <label className="text-xs text-amber-800 font-medium block mb-1">Valor da Entrada (R$)</label>
                    <Input
                      type="number"
                      step="0.01"
                      placeholder="Valor pago agora..."
                      value={valorEntrada}
                      onChange={(e) => setValorEntrada(e.target.value)}
                    />
                    <p className="text-xs text-amber-700 mt-1 font-medium">
                      Saldo restante: R$ {saldoPendente.toFixed(2).replace('.', ',')}
                    </p>
                  </div>
                )}
              </div>

              {/* RESUMO FINANCEIRO AO VIVO */}
              <div className="p-4 bg-gray-50 border border-gray-200 rounded-xl space-y-2 text-sm">
                <div className="flex justify-between text-gray-600">
                  <span>Valor Bruto:</span>
                  <span>R$ {valorTotalBruto.toFixed(2).replace('.', ',')}</span>
                </div>
                {!['dinheiro', 'pix'].includes(formaPagamento) && (
                  <div className="flex justify-between text-red-600">
                    <span>Taxa Maquininha ({(percentualTaxa * 100).toFixed(2)}%):</span>
                    <span>- R$ {valorDesconto.toFixed(2).replace('.', ',')}</span>
                  </div>
                )}
                <div className="flex justify-between text-emerald-700 font-semibold border-t border-gray-200 pt-2">
                  <span>Líquido para Clínica & Dentistas:</span>
                  <span>R$ {valorLiquido.toFixed(2).replace('.', ',')}</span>
                </div>
              </div>
            </CardContent>
            <CardFooter>
              <Button
                className="w-full text-base h-12"
                onClick={handleFinalizar}
                disabled={!pacienteId || procedimentosAdd.length === 0 || criarAtendimento.isPending}
              >
                {criarAtendimento.isPending ? 'Finalizando...' : 'Finalizar Atendimento'}
              </Button>
            </CardFooter>
          </Card>
        </div>
      </div>
    </div>
  );
}
