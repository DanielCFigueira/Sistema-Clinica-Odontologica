import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '../services/api';
import { getClinicaId } from '../lib/auth';
import { useToast } from '../components/ui/toast';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select } from '../components/ui/select';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '../components/ui/card';
import { Plus, CreditCard, Sliders, ShieldCheck } from 'lucide-react';

export default function Configuracoes() {
  const queryClient = useQueryClient();
  const clinicaId = getClinicaId();
  const { addToast } = useToast();
  const [tabAtiva, setTabAtiva] = useState<'taxas' | 'financeiro'>('taxas');

  // Estado Form Taxa
  const [bandeira, setBandeira] = useState('visa');
  const [formaPagamento, setFormaPagamento] = useState('debito');
  const [parcelas, setParcelas] = useState(1);
  const [taxa, setTaxa] = useState('');
  const [inicioVigenciaTaxa, setInicioVigenciaTaxa] = useState(new Date().toISOString().split('T')[0]);

  // Estado Form Config Financeira
  const [cenarioComissao, setCenarioComissao] = useState('unificado');
  const [comissaoBase, setComissaoBase] = useState('0.20');
  const [comissaoBonus, setComissaoBonus] = useState('0.30');
  const [metaFaturamento, setMetaFaturamento] = useState('10000.00');
  const [pctEspecialista, setPctEspecialista] = useState('0.50');
  const [pctVendedor, setPctVendedor] = useState('0.10');
  const [comissaoProtese, setComissaoProtese] = useState('0.30');
  const [inicioVigenciaConfig, setInicioVigenciaConfig] = useState(new Date().toISOString().split('T')[0]);

  // Queries
  const { data: taxas, isLoading: loadingTaxas } = useQuery({
    queryKey: ['taxas', clinicaId],
    queryFn: async () => (await api.get(`/configuracoes/taxas?clinica_id=${clinicaId}`)).data
  });

  const { data: configFinanceira, isLoading: loadingConfig } = useQuery({
    queryKey: ['configFinanceira', clinicaId],
    queryFn: async () => (await api.get(`/configuracoes/financeira?clinica_id=${clinicaId}`)).data
  });

  // Mutations
  const salvarTaxa = useMutation({
    mutationFn: async (nova: any) => (await api.post('/configuracoes/taxas', nova)).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['taxas'] });
      setTaxa('');
      addToast('Taxa atualizada com sucesso!');
    },
    onError: () => addToast('Erro ao salvar taxa', 'error')
  });

  const salvarConfigFinanceira = useMutation({
    mutationFn: async (nova: any) => (await api.post('/configuracoes/financeira', nova)).data,
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['configFinanceira'] });
      addToast('Parâmetros financeiros atualizados!');
    },
    onError: () => addToast('Erro ao salvar parâmetros financeiros', 'error')
  });

  const handleSubmitTaxa = (e: React.FormEvent) => {
    e.preventDefault();
    salvarTaxa.mutate({
      clinica_id: clinicaId,
      bandeira,
      forma_pagamento: formaPagamento,
      parcelas: parseInt(parcelas.toString()),
      taxa_percentual: parseFloat(taxa) / 100,
      vigencia_inicio: inicioVigenciaTaxa
    });
  };

  const handleSubmitConfig = (e: React.FormEvent) => {
    e.preventDefault();
    salvarConfigFinanceira.mutate({
      clinica_id: clinicaId,
      cenario_comissao_geral: cenarioComissao,
      comissao_geral_base: parseFloat(comissaoBase),
      comissao_geral_bonus: parseFloat(comissaoBonus),
      meta_faturamento_geral: parseFloat(metaFaturamento),
      pct_execucao_especialista: parseFloat(pctEspecialista),
      pct_venda_indicacao: parseFloat(pctVendedor),
      comissao_protese: parseFloat(comissaoProtese),
      vigencia_inicio: inicioVigenciaConfig
    });
  };

  return (
    <div className="space-y-6 max-w-6xl mx-auto">
      <div>
        <h2 className="text-2xl font-bold tracking-tight text-gray-900">Painel de Configurações & Parâmetros Flexíveis</h2>
        <p className="text-gray-500 text-sm">Gerenciamento dinâmico de taxas transacionais e regras de comissionamento.</p>
      </div>

      {/* TABS HEADER */}
      <div className="flex gap-2 border-b border-gray-200">
        <button
          onClick={() => setTabAtiva('taxas')}
          className={`flex items-center gap-2 px-4 py-3 text-sm font-semibold border-b-2 transition-all ${
            tabAtiva === 'taxas'
              ? 'border-brand-600 text-brand-600'
              : 'border-transparent text-gray-500 hover:text-gray-800'
          }`}
        >
          <CreditCard className="h-4 w-4" />
          Taxas de Maquininha
        </button>
        <button
          onClick={() => setTabAtiva('financeiro')}
          className={`flex items-center gap-2 px-4 py-3 text-sm font-semibold border-b-2 transition-all ${
            tabAtiva === 'financeiro'
              ? 'border-brand-600 text-brand-600'
              : 'border-transparent text-gray-500 hover:text-gray-800'
          }`}
        >
          <Sliders className="h-4 w-4" />
          Parâmetros Financeiros & Regras de Rateio
        </button>
      </div>

      {/* TAB 1: TAXAS */}
      {tabAtiva === 'taxas' && (
        <div className="grid gap-6 md:grid-cols-3">
          <Card className="md:col-span-1">
            <CardHeader>
              <CardTitle className="text-base font-semibold">Nova Taxa de Cartão</CardTitle>
              <CardDescription>Cadastra a taxa em vigor para novos lançamentos.</CardDescription>
            </CardHeader>
            <CardContent>
              <form onSubmit={handleSubmitTaxa} className="space-y-4">
                <div>
                  <label className="text-xs font-medium text-gray-700 block mb-1">Bandeira</label>
                  <Select value={bandeira} onChange={(e) => setBandeira(e.target.value)}>
                    <option value="visa">Visa</option>
                    <option value="master">Mastercard</option>
                    <option value="elo">Elo</option>
                    <option value="amex">Amex</option>
                    <option value="outras">Outras</option>
                  </Select>
                </div>
                <div>
                  <label className="text-xs font-medium text-gray-700 block mb-1">Forma</label>
                  <Select value={formaPagamento} onChange={(e) => setFormaPagamento(e.target.value)}>
                    <option value="debito">Débito</option>
                    <option value="credito">Crédito</option>
                  </Select>
                </div>
                <div>
                  <label className="text-xs font-medium text-gray-700 block mb-1">Nº Parcelas</label>
                  <Input type="number" min="1" max="12" value={parcelas} onChange={(e) => setParcelas(parseInt(e.target.value) || 1)} required />
                </div>
                <div>
                  <label className="text-xs font-medium text-gray-700 block mb-1">Taxa (%)</label>
                  <Input type="number" step="0.01" placeholder="Ex: 4.5" value={taxa} onChange={(e) => setTaxa(e.target.value)} required />
                </div>
                <div>
                  <label className="text-xs font-medium text-gray-700 block mb-1">Vigência Inicial</label>
                  <Input type="date" value={inicioVigenciaTaxa} onChange={(e) => setInicioVigenciaTaxa(e.target.value)} required />
                </div>
                <Button type="submit" className="w-full" disabled={salvarTaxa.isPending}>
                  <Plus className="mr-2 h-4 w-4" /> Salvar Taxa
                </Button>
              </form>
            </CardContent>
          </Card>

          <Card className="md:col-span-2">
            <CardHeader>
              <CardTitle className="text-base font-semibold">Taxas Ativas em Vigência</CardTitle>
            </CardHeader>
            <CardContent>
              {loadingTaxas ? (
                <p className="text-sm text-gray-500">Carregando taxas...</p>
              ) : (
                <div className="rounded-xl border border-gray-200 overflow-hidden">
                  <table className="w-full text-sm text-left">
                    <thead className="bg-gray-50 border-b border-gray-200 text-gray-600 font-medium">
                      <tr>
                        <th className="px-4 py-3">Bandeira</th>
                        <th className="px-4 py-3">Forma</th>
                        <th className="px-4 py-3 text-center">Parcelas</th>
                        <th className="px-4 py-3 text-right">Taxa Percentual</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-gray-100">
                      {taxas?.map((t: any) => (
                        <tr key={t.id} className="hover:bg-gray-50">
                          <td className="px-4 py-3 font-semibold capitalize text-gray-900 flex items-center gap-2">
                            <CreditCard className="h-4 w-4 text-brand-500" />
                            {t.bandeira}
                          </td>
                          <td className="px-4 py-3 capitalize text-gray-600">{t.forma_pagamento}</td>
                          <td className="px-4 py-3 text-center font-medium">{t.parcelas}x</td>
                          <td className="px-4 py-3 text-right font-bold text-red-600">
                            {(parseFloat(t.taxa_percentual) * 100).toFixed(2).replace('.', ',')}%
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </CardContent>
          </Card>
        </div>
      )}

      {/* TAB 2: PARÂMETROS FINANCEIROS */}
      {tabAtiva === 'financeiro' && (
        <Card className="max-w-3xl mx-auto">
          <CardHeader>
            <CardTitle className="text-lg flex items-center gap-2">
              <ShieldCheck className="h-5 w-5 text-emerald-600" />
              Configuração Geral de Repasses & Comissões
            </CardTitle>
            <CardDescription>
              Ajuste as regras de comissionamento de especialistas, vendedores (10%) e próteses. As regras entram em vigor imediatamente para novos atendimentos.
            </CardDescription>
          </CardHeader>
          <CardContent>
            <form onSubmit={handleSubmitConfig} className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="text-xs font-medium text-gray-700 block mb-1">Cenário de Comissão</label>
                  <Select value={cenarioComissao} onChange={(e) => setCenarioComissao(e.target.value)}>
                    <option value="unificado">Cenário 1: Unificado (Regra única clínica)</option>
                    <option value="individual">Cenário 2: Individual (Metas por dentista)</option>
                  </Select>
                </div>
                <div>
                  <label className="text-xs font-medium text-gray-700 block mb-1">Comissão Geral Base (%)</label>
                  <Input type="number" step="0.01" value={comissaoBase} onChange={(e) => setComissaoBase(e.target.value)} required />
                </div>
                <div>
                  <label className="text-xs font-medium text-gray-700 block mb-1">Comissão Bônus (%)</label>
                  <Input type="number" step="0.01" value={comissaoBonus} onChange={(e) => setComissaoBonus(e.target.value)} required />
                </div>
                <div>
                  <label className="text-xs font-medium text-gray-700 block mb-1">Meta Faturamento (R$)</label>
                  <Input type="number" step="100" value={metaFaturamento} onChange={(e) => setMetaFaturamento(e.target.value)} required />
                </div>
                <div>
                  <label className="text-xs font-medium text-gray-700 block mb-1">% Execução Especialista (ex: Canal/Cirurgia)</label>
                  <Input type="number" step="0.01" value={pctEspecialista} onChange={(e) => setPctEspecialista(e.target.value)} required />
                </div>
                <div>
                  <label className="text-xs font-medium text-gray-700 block mb-1">% Vendedor / Indicação (Dentista Geral)</label>
                  <Input type="number" step="0.01" value={pctVendedor} onChange={(e) => setPctVendedor(e.target.value)} required />
                </div>
                <div>
                  <label className="text-xs font-medium text-gray-700 block mb-1">Comissão Prótese (%)</label>
                  <Input type="number" step="0.01" value={comissaoProtese} onChange={(e) => setComissaoProtese(e.target.value)} required />
                </div>
                <div>
                  <label className="text-xs font-medium text-gray-700 block mb-1">Vigência Inicial</label>
                  <Input type="date" value={inicioVigenciaConfig} onChange={(e) => setInicioVigenciaConfig(e.target.value)} required />
                </div>
              </div>
              <Button type="submit" className="w-full mt-4" disabled={salvarConfigFinanceira.isPending}>
                Atualizar Parâmetros Financeiros
              </Button>
            </form>
          </CardContent>
        </Card>
      )}
    </div>
  );
}
