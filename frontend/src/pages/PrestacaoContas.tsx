import { useState } from 'react';
import { useQuery } from '@tanstack/react-query';
import { api } from '../services/api';
import { getClinicaId } from '../lib/auth';
import { Card, CardContent, CardHeader, CardTitle } from '../components/ui/card';
import { Input } from '../components/ui/input';
import { Button } from '../components/ui/button';
import { Skeleton } from '../components/ui/skeleton';
import { Calculator, Printer, User } from 'lucide-react';

interface PrestacaoDentista {
  nome: string;
  perfil: string;
  quantidade_procedimentos: number;
  total_comissao_execucao: number;
  total_comissao_venda: number;
  total_comissao: number;
}

interface PrestacaoContasResponse {
  data_inicio: string;
  data_fim: string;
  dentistas: PrestacaoDentista[];
  resumo: {
    total_procedimentos: number;
    total_geral_comissoes: number;
  };
}

export default function PrestacaoContas() {
  const clinicaId = getClinicaId();
  const [dataInicio, setDataInicio] = useState('');
  const [dataFim, setDataFim] = useState('');

  const { data, isLoading, refetch } = useQuery<PrestacaoContasResponse>({
    queryKey: ['prestacao-contas', clinicaId, dataInicio, dataFim],
    queryFn: async () => {
      const params = new URLSearchParams({ clinica_id: clinicaId.toString() });
      if (dataInicio) params.append('data_inicio', dataInicio);
      if (dataFim) params.append('data_fim', dataFim);
      
      const response = await api.get(`/relatorios/prestacao-contas?${params.toString()}`);
      return response.data;
    },
  });

  const formatCurrency = (value: number) => 
    new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(value || 0);

  const handlePrint = () => {
    window.print();
  };

  return (
    <div className="space-y-6 animate-in fade-in duration-500">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 print:hidden">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 flex items-center gap-2">
            <Calculator className="w-6 h-6 text-brand-600" />
            Prestação de Contas
          </h1>
          <p className="text-sm text-gray-500">Extrato de repasses e comissões por dentista.</p>
        </div>
        <div className="flex items-center gap-3 w-full sm:w-auto">
          <Input 
            type="date" 
            value={dataInicio} 
            onChange={(e) => setDataInicio(e.target.value)}
            className="w-full sm:w-auto"
          />
          <span className="text-gray-400">até</span>
          <Input 
            type="date" 
            value={dataFim} 
            onChange={(e) => setDataFim(e.target.value)}
            className="w-full sm:w-auto"
          />
          <Button variant="outline" onClick={handlePrint} className="hidden sm:flex">
            <Printer className="w-4 h-4 mr-2" />
            Imprimir
          </Button>
        </div>
      </div>

      {isLoading ? (
        <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3].map(i => (
            <Skeleton key={i} className="h-48 w-full rounded-2xl" />
          ))}
        </div>
      ) : data?.dentistas?.length === 0 ? (
        <Card className="print:shadow-none print:border-gray-300">
          <CardContent className="flex flex-col items-center justify-center py-16 text-center">
            <Calculator className="w-12 h-12 text-gray-300 mb-4" />
            <h3 className="text-lg font-medium text-gray-900 mb-1">Nenhum dado encontrado</h3>
            <p className="text-gray-500">Não há registros de comissão para o período selecionado.</p>
          </CardContent>
        </Card>
      ) : (
        <div className="space-y-6">
          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            {data?.dentistas.map((dentista, i) => (
              <Card key={i} className="border-t-4 border-t-brand-500 print:shadow-none print:border print:border-t-4 print:border-gray-300 print:break-inside-avoid">
                <CardHeader className="pb-2">
                  <div className="flex items-center gap-3">
                    <div className="w-10 h-10 rounded-full bg-brand-50 flex items-center justify-center text-brand-600">
                      <User className="w-5 h-5" />
                    </div>
                    <div>
                      <CardTitle className="text-lg">{dentista.nome}</CardTitle>
                      <p className="text-xs text-gray-500 capitalize">{dentista.perfil}</p>
                    </div>
                  </div>
                </CardHeader>
                <CardContent>
                  <div className="space-y-3 mt-4">
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-600">Procedimentos:</span>
                      <span className="font-medium text-gray-900">{dentista.quantidade_procedimentos}</span>
                    </div>
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-600">Comissão (Execução):</span>
                      <span className="font-medium text-gray-900">{formatCurrency(dentista.total_comissao_execucao)}</span>
                    </div>
                    <div className="flex justify-between text-sm pb-3 border-b border-gray-100">
                      <span className="text-gray-600">Comissão (Venda/Indicação):</span>
                      <span className="font-medium text-gray-900">{formatCurrency(dentista.total_comissao_venda)}</span>
                    </div>
                    <div className="flex justify-between pt-1">
                      <span className="font-medium text-gray-900">Total a Pagar:</span>
                      <span className="font-bold text-brand-600 text-lg">
                        {formatCurrency(dentista.total_comissao)}
                      </span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            ))}
          </div>

          <Card className="bg-brand-50/50 border-brand-100 print:shadow-none print:border-gray-300">
            <CardContent className="p-6 flex justify-between items-center">
              <div>
                <p className="text-sm font-medium text-brand-600 mb-1">Resumo do Período</p>
                <p className="text-2xl font-bold text-gray-900">
                  {data?.resumo.total_procedimentos} procedimentos
                </p>
              </div>
              <div className="text-right">
                <p className="text-sm font-medium text-brand-600 mb-1">Total de Repasses</p>
                <p className="text-3xl font-bold text-brand-700">
                  {formatCurrency(data?.resumo.total_geral_comissoes || 0)}
                </p>
              </div>
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
