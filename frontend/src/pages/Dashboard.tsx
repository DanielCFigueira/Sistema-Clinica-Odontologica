import { useQuery } from '@tanstack/react-query';
import { 
  Users, 
  Stethoscope, 
  TrendingUp, 
  CreditCard,
  ArrowUpRight
} from 'lucide-react';
import { api } from '../services/api';
import { Card, CardContent } from '../components/ui/card';
import { Skeleton } from '../components/ui/skeleton';
import { getClinicaId, getUserInfo } from '../lib/auth';

export default function Dashboard() {
  const clinicaId = getClinicaId();
  const user = getUserInfo();

  const { data, isLoading } = useQuery({
    queryKey: ['dashboard', clinicaId],
    queryFn: async () => {
      const response = await api.get(`/relatorios/dashboard?clinica_id=${clinicaId}`);
      return response.data;
    },
  });

  const formatCurrency = (value: number) => {
    return new Intl.NumberFormat('pt-BR', {
      style: 'currency',
      currency: 'BRL',
    }).format(value || 0);
  };

  const metrics = [
    {
      title: 'Faturamento Total',
      value: formatCurrency(data?.faturamento_total),
      icon: TrendingUp,
      color: 'text-emerald-600',
      bg: 'bg-emerald-100',
      gradient: 'from-emerald-500/10 to-transparent',
    },
    {
      title: 'Pacientes Ativos',
      value: data?.total_pacientes || 0,
      icon: Users,
      color: 'text-brand-600',
      bg: 'bg-brand-100',
      gradient: 'from-brand-500/10 to-transparent',
    },
    {
      title: 'Atendimentos Mês',
      value: data?.atendimentos_mes || 0,
      icon: Stethoscope,
      color: 'text-purple-600',
      bg: 'bg-purple-100',
      gradient: 'from-purple-500/10 to-transparent',
    },
    {
      title: 'A Receber',
      value: formatCurrency(data?.contas_receber),
      icon: CreditCard,
      color: 'text-amber-600',
      bg: 'bg-amber-100',
      gradient: 'from-amber-500/10 to-transparent',
    },
  ];

  return (
    <div className="space-y-8 animate-in fade-in duration-500">
      <div className="flex flex-col gap-2">
        <h1 className="text-3xl font-bold text-gray-900 tracking-tight">
          Olá, {user?.nome?.split(' ')[0] || 'Doutor'}! 👋
        </h1>
        <p className="text-gray-500">
          Aqui está o resumo do desempenho da sua clínica hoje.
        </p>
      </div>

      <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-4">
        {metrics.map((metric, i) => (
          <Card key={i} className={`relative overflow-hidden group border-0 shadow-sm hover:shadow-md transition-all duration-300`}>
            <div className={`absolute inset-0 bg-gradient-to-br ${metric.gradient} opacity-50 pointer-events-none`} />
            <CardContent className="p-6">
              <div className="flex items-center justify-between mb-4">
                <div className={`w-12 h-12 rounded-2xl ${metric.bg} flex items-center justify-center`}>
                  <metric.icon className={`w-6 h-6 ${metric.color}`} />
                </div>
                <div className="w-8 h-8 rounded-full bg-gray-50 flex items-center justify-center opacity-0 group-hover:opacity-100 transition-opacity">
                  <ArrowUpRight className="w-4 h-4 text-gray-400" />
                </div>
              </div>
              <div>
                <p className="text-sm font-medium text-gray-500 mb-1">{metric.title}</p>
                {isLoading ? (
                  <Skeleton className="h-8 w-24" />
                ) : (
                  <h3 className="text-2xl font-bold text-gray-900">{metric.value}</h3>
                )}
              </div>
            </CardContent>
          </Card>
        ))}
      </div>

      <div className="grid gap-6 md:grid-cols-2">
        <Card>
          <CardContent className="p-6">
            <h3 className="font-semibold text-gray-900 mb-4">Atendimentos Recentes</h3>
            {isLoading ? (
              <div className="space-y-4">
                {[1, 2, 3].map(i => (
                  <Skeleton key={i} className="h-16 w-full rounded-xl" />
                ))}
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center py-8 text-center">
                <div className="w-16 h-16 bg-gray-50 rounded-full flex items-center justify-center mb-3">
                  <Stethoscope className="w-8 h-8 text-gray-300" />
                </div>
                <p className="text-gray-500 text-sm">Os últimos atendimentos aparecerão aqui.</p>
              </div>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardContent className="p-6">
            <h3 className="font-semibold text-gray-900 mb-4">Próximos Retornos</h3>
            {isLoading ? (
              <div className="space-y-4">
                {[1, 2, 3].map(i => (
                  <Skeleton key={i} className="h-16 w-full rounded-xl" />
                ))}
              </div>
            ) : (
              <div className="flex flex-col items-center justify-center py-8 text-center">
                <div className="w-16 h-16 bg-gray-50 rounded-full flex items-center justify-center mb-3">
                  <Users className="w-8 h-8 text-gray-300" />
                </div>
                <p className="text-gray-500 text-sm">Nenhum paciente agendado para retorno.</p>
              </div>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}
