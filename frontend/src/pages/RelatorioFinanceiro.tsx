import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../services/api';
import { getClinicaId } from '../lib/auth';
import { Card, CardContent } from '../components/ui/card';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';
import { Skeleton } from '../components/ui/skeleton';
import { Search, Printer, Download, TrendingUp, TrendingDown, DollarSign } from 'lucide-react';

interface RelatorioItem {
  id: number;
  data: string;
  tipo: 'ENTRADA' | 'SAIDA';
  valor: number;
  descricao: string;
  categoria: string;
  paciente_nome?: string;
  forma_pagamento?: string;
}

export default function RelatorioFinanceiro() {
  const clinicaId = getClinicaId();
  const [dataInicio, setDataInicio] = useState('');
  const [dataFim, setDataFim] = useState('');
  const [busca, setBusca] = useState('');

  const { data: transacoes, isLoading } = useQuery<RelatorioItem[]>({
    queryKey: ['relatorio-financeiro', clinicaId, dataInicio, dataFim],
    queryFn: async () => {
      const params = new URLSearchParams({ clinica_id: clinicaId.toString() });
      if (dataInicio) params.append('data_inicio', dataInicio);
      if (dataFim) params.append('data_fim', dataFim);
      
      const response = await api.get(`/relatorios/financeiro?${params.toString()}`);
      return response.data || [];
    },
  });

  const formatCurrency = (value: number) => 
    new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(value || 0);

  const formatDate = (dateStr: string) => {
    try {
      return new Intl.DateTimeFormat('pt-BR').format(new Date(dateStr));
    } catch {
      return dateStr;
    }
  };

  const filteredTransacoes = (transacoes || []).filter(t => 
    t.descricao.toLowerCase().includes(busca.toLowerCase()) ||
    t.categoria.toLowerCase().includes(busca.toLowerCase()) ||
    (t.paciente_nome && t.paciente_nome.toLowerCase().includes(busca.toLowerCase()))
  );

  const totais = filteredTransacoes.reduce((acc, curr) => {
    if (curr.tipo === 'ENTRADA') acc.entradas += curr.valor;
    if (curr.tipo === 'SAIDA') acc.saidas += curr.valor;
    acc.saldo = acc.entradas - acc.saidas;
    return acc;
  }, { entradas: 0, saidas: 0, saldo: 0 });

  const handlePrint = () => window.print();
  
  const handleExportCSV = () => {
    if (!filteredTransacoes.length) return;
    const headers = ['Data', 'Tipo', 'Descrição', 'Categoria', 'Paciente', 'Forma Pagamento', 'Valor'];
    const csvContent = [
      headers.join(','),
      ...filteredTransacoes.map(t => [
        formatDate(t.data),
        t.tipo,
        `"${t.descricao}"`,
        `"${t.categoria}"`,
        `"${t.paciente_nome || ''}"`,
        `"${t.forma_pagamento || ''}"`,
        t.valor
      ].join(','))
    ].join('\n');

    const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
    const link = document.createElement('a');
    link.href = URL.createObjectURL(blob);
    link.download = `relatorio_financeiro_${new Date().toISOString().split('T')[0]}.csv`;
    link.click();
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-500">
      <div className="flex flex-col md:flex-row justify-between items-start md:items-center gap-4 print:hidden">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Relatório Financeiro</h1>
          <p className="text-sm text-gray-500">Acompanhe as entradas e saídas da clínica.</p>
        </div>
        <div className="flex flex-wrap items-center gap-3 w-full md:w-auto">
          <Input 
            type="date" 
            value={dataInicio} 
            onChange={(e) => setDataInicio(e.target.value)}
            className="w-full sm:w-auto"
          />
          <span className="text-gray-400 hidden sm:inline">até</span>
          <Input 
            type="date" 
            value={dataFim} 
            onChange={(e) => setDataFim(e.target.value)}
            className="w-full sm:w-auto"
          />
          <div className="flex gap-2 w-full sm:w-auto mt-2 sm:mt-0">
            <Button variant="outline" onClick={handlePrint} className="flex-1 sm:flex-none">
              <Printer className="w-4 h-4 sm:mr-2" />
              <span className="hidden sm:inline">Imprimir</span>
            </Button>
            <Button variant="outline" onClick={handleExportCSV} className="flex-1 sm:flex-none">
              <Download className="w-4 h-4 sm:mr-2" />
              <span className="hidden sm:inline">Exportar</span>
            </Button>
          </div>
        </div>
      </div>

      <div className="grid gap-4 md:grid-cols-3">
        <Card className="bg-emerald-50/50 border-emerald-100 print:shadow-none print:border-gray-300">
          <CardContent className="p-6">
            <div className="flex justify-between items-start">
              <div>
                <p className="text-sm font-medium text-emerald-600 mb-1">Total Entradas</p>
                <h3 className="text-2xl font-bold text-emerald-700">{formatCurrency(totais.entradas)}</h3>
              </div>
              <div className="w-10 h-10 rounded-full bg-emerald-100 flex items-center justify-center">
                <TrendingUp className="w-5 h-5 text-emerald-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card className="bg-red-50/50 border-red-100 print:shadow-none print:border-gray-300">
          <CardContent className="p-6">
            <div className="flex justify-between items-start">
              <div>
                <p className="text-sm font-medium text-red-600 mb-1">Total Saídas</p>
                <h3 className="text-2xl font-bold text-red-700">{formatCurrency(totais.saidas)}</h3>
              </div>
              <div className="w-10 h-10 rounded-full bg-red-100 flex items-center justify-center">
                <TrendingDown className="w-5 h-5 text-red-600" />
              </div>
            </div>
          </CardContent>
        </Card>
        <Card className={`${totais.saldo >= 0 ? 'bg-brand-50/50 border-brand-100' : 'bg-orange-50/50 border-orange-100'} print:shadow-none print:border-gray-300`}>
          <CardContent className="p-6">
            <div className="flex justify-between items-start">
              <div>
                <p className={`text-sm font-medium mb-1 ${totais.saldo >= 0 ? 'text-brand-600' : 'text-orange-600'}`}>Saldo Líquido</p>
                <h3 className={`text-2xl font-bold ${totais.saldo >= 0 ? 'text-brand-700' : 'text-orange-700'}`}>{formatCurrency(totais.saldo)}</h3>
              </div>
              <div className={`w-10 h-10 rounded-full flex items-center justify-center ${totais.saldo >= 0 ? 'bg-brand-100' : 'bg-orange-100'}`}>
                <DollarSign className={`w-5 h-5 ${totais.saldo >= 0 ? 'text-brand-600' : 'text-orange-600'}`} />
              </div>
            </div>
          </CardContent>
        </Card>
      </div>

      <Card className="print:shadow-none print:border-gray-300">
        <CardContent className="p-0">
          <div className="p-4 border-b border-gray-100 bg-gray-50/50 rounded-t-2xl print:hidden">
            <div className="relative max-w-md">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 w-5 h-5" />
              <Input
                placeholder="Buscar por descrição, paciente ou categoria..."
                value={busca}
                onChange={(e) => setBusca(e.target.value)}
                className="pl-10 bg-white"
              />
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-gray-500 uppercase bg-gray-50 border-b border-gray-100 print:bg-white">
                <tr>
                  <th className="px-6 py-4 font-medium">Data</th>
                  <th className="px-6 py-4 font-medium">Descrição</th>
                  <th className="px-6 py-4 font-medium">Categoria / Paciente</th>
                  <th className="px-6 py-4 font-medium">Tipo</th>
                  <th className="px-6 py-4 font-medium text-right">Valor</th>
                </tr>
              </thead>
              <tbody>
                {isLoading ? (
                  Array(5).fill(0).map((_, i) => (
                    <tr key={i} className="border-b border-gray-50">
                      <td className="px-6 py-4"><Skeleton className="h-4 w-24" /></td>
                      <td className="px-6 py-4"><Skeleton className="h-4 w-48" /></td>
                      <td className="px-6 py-4"><Skeleton className="h-4 w-32" /></td>
                      <td className="px-6 py-4"><Skeleton className="h-6 w-16 rounded-full" /></td>
                      <td className="px-6 py-4"><Skeleton className="h-4 w-24 ml-auto" /></td>
                    </tr>
                  ))
                ) : filteredTransacoes.length === 0 ? (
                  <tr>
                    <td colSpan={5} className="px-6 py-12 text-center text-gray-500">
                      Nenhuma transação encontrada no período.
                    </td>
                  </tr>
                ) : (
                  filteredTransacoes.map((item) => (
                    <tr key={item.id} className="bg-white border-b border-gray-50 hover:bg-gray-50/50 transition-colors print:border-b-gray-200">
                      <td className="px-6 py-4 text-gray-600">{formatDate(item.data)}</td>
                      <td className="px-6 py-4 font-medium text-gray-900">
                        {item.descricao}
                        {item.forma_pagamento && (
                          <span className="block text-xs font-normal text-gray-500 mt-1">
                            {item.forma_pagamento}
                          </span>
                        )}
                      </td>
                      <td className="px-6 py-4">
                        <span className="text-gray-900">{item.categoria}</span>
                        {item.paciente_nome && (
                          <span className="block text-xs text-gray-500 mt-1">
                            Paciente: {item.paciente_nome}
                          </span>
                        )}
                      </td>
                      <td className="px-6 py-4">
                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${
                          item.tipo === 'ENTRADA' ? 'bg-emerald-100 text-emerald-700' : 'bg-red-100 text-red-700'
                        }`}>
                          {item.tipo}
                        </span>
                      </td>
                      <td className={`px-6 py-4 text-right font-medium ${
                        item.tipo === 'ENTRADA' ? 'text-emerald-600' : 'text-red-600'
                      }`}>
                        {item.tipo === 'ENTRADA' ? '+' : '-'}{formatCurrency(item.valor)}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
