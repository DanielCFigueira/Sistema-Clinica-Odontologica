import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Plus, Search, Pencil, Trash2, Loader2 } from 'lucide-react';
import { api } from '../services/api';
import { useToast } from '../components/ui/toast';
import { getClinicaId } from '../lib/auth';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Select } from '../components/ui/select';
import { Card, CardContent } from '../components/ui/card';
import { Skeleton } from '../components/ui/skeleton';

interface Procedimento {
  id: number;
  nome: string;
  categoria: string;
  natureza: string;
  valor_atual: number;
  ativo: boolean;
}

export default function Procedimentos() {
  const clinicaId = getClinicaId();
  const queryClient = useQueryClient();
  const { addToast } = useToast();
  
  const [busca, setBusca] = useState('');
  const [modalOpen, setModalOpen] = useState(false);
  const [editingProc, setEditingProc] = useState<Procedimento | null>(null);

  const { data: procedimentos, isLoading } = useQuery<Procedimento[]>({
    queryKey: ['procedimentos', clinicaId],
    queryFn: async () => {
      const response = await api.get(`/procedimentos?clinica_id=${clinicaId}`);
      return response.data;
    },
  });

  const saveMutation = useMutation({
    mutationFn: async (dados: Partial<Procedimento>) => {
      if (editingProc) {
        return api.put(`/procedimentos/${editingProc.id}`, dados);
      }
      return api.post('/procedimentos', { ...dados, clinica_id: clinicaId });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['procedimentos'] });
      addToast(`Procedimento ${editingProc ? 'atualizado' : 'cadastrado'} com sucesso!`);
      setModalOpen(false);
      setEditingProc(null);
    },
    onError: () => addToast('Erro ao salvar procedimento', 'error'),
  });

  const deleteMutation = useMutation({
    mutationFn: async (id: number) => api.delete(`/procedimentos/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['procedimentos'] });
      addToast('Procedimento removido com sucesso!');
    },
    onError: () => addToast('Erro ao remover procedimento', 'error'),
  });

  const formatCurrency = (value: number) => 
    new Intl.NumberFormat('pt-BR', { style: 'currency', currency: 'BRL' }).format(value);

  const filteredProcs = procedimentos?.filter(p => 
    p.nome.toLowerCase().includes(busca.toLowerCase()) ||
    p.categoria.toLowerCase().includes(busca.toLowerCase())
  );

  return (
    <div className="space-y-6 animate-in fade-in duration-500">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Procedimentos</h1>
          <p className="text-sm text-gray-500">Gerencie o catálogo de procedimentos.</p>
        </div>
        <Button onClick={() => { setEditingProc(null); setModalOpen(true); }}>
          <Plus className="w-5 h-5 mr-2" />
          Novo Procedimento
        </Button>
      </div>

      <Card>
        <CardContent className="p-0">
          <div className="p-4 border-b border-gray-100 bg-gray-50/50 rounded-t-2xl">
            <div className="relative max-w-md">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 w-5 h-5" />
              <Input
                placeholder="Buscar por nome ou categoria..."
                value={busca}
                onChange={(e) => setBusca(e.target.value)}
                className="pl-10 bg-white"
              />
            </div>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs text-gray-500 uppercase bg-gray-50 border-b border-gray-100">
                <tr>
                  <th className="px-6 py-4 font-medium">Nome</th>
                  <th className="px-6 py-4 font-medium">Categoria</th>
                  <th className="px-6 py-4 font-medium">Natureza</th>
                  <th className="px-6 py-4 font-medium">Valor</th>
                  <th className="px-6 py-4 font-medium">Status</th>
                  <th className="px-6 py-4 font-medium text-right">Ações</th>
                </tr>
              </thead>
              <tbody>
                {isLoading ? (
                  Array(5).fill(0).map((_, i) => (
                    <tr key={i} className="border-b border-gray-50">
                      <td className="px-6 py-4"><Skeleton className="h-4 w-32" /></td>
                      <td className="px-6 py-4"><Skeleton className="h-4 w-24" /></td>
                      <td className="px-6 py-4"><Skeleton className="h-4 w-20" /></td>
                      <td className="px-6 py-4"><Skeleton className="h-4 w-20" /></td>
                      <td className="px-6 py-4"><Skeleton className="h-4 w-16" /></td>
                      <td className="px-6 py-4"><Skeleton className="h-8 w-16 ml-auto" /></td>
                    </tr>
                  ))
                ) : filteredProcs?.length === 0 ? (
                  <tr>
                    <td colSpan={6} className="px-6 py-12 text-center text-gray-500">
                      Nenhum procedimento encontrado.
                    </td>
                  </tr>
                ) : (
                  filteredProcs?.map((proc) => (
                    <tr key={proc.id} className="bg-white border-b border-gray-50 hover:bg-brand-50/30 transition-colors">
                      <td className="px-6 py-4 font-medium text-gray-900">{proc.nome}</td>
                      <td className="px-6 py-4 text-gray-600">{proc.categoria}</td>
                      <td className="px-6 py-4 text-gray-600 capitalize">{proc.natureza}</td>
                      <td className="px-6 py-4 text-gray-900 font-medium">{formatCurrency(proc.valor_atual)}</td>
                      <td className="px-6 py-4">
                        <span className={`px-2 py-1 rounded-full text-xs font-medium ${proc.ativo ? 'bg-emerald-100 text-emerald-700' : 'bg-red-100 text-red-700'}`}>
                          {proc.ativo ? 'Ativo' : 'Inativo'}
                        </span>
                      </td>
                      <td className="px-6 py-4 text-right space-x-2">
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => { setEditingProc(proc); setModalOpen(true); }}
                          className="text-brand-600 hover:text-brand-700 hover:bg-brand-100"
                        >
                          <Pencil className="w-4 h-4" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => {
                            if (window.confirm('Deseja realmente remover este procedimento?')) {
                              deleteMutation.mutate(proc.id);
                            }
                          }}
                          className="text-red-500 hover:text-red-600 hover:bg-red-50"
                        >
                          <Trash2 className="w-4 h-4" />
                        </Button>
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </CardContent>
      </Card>

      {modalOpen && (
        <div className="fixed inset-0 bg-gray-900/50 backdrop-blur-sm flex items-center justify-center z-50 p-4">
          <Card className="w-full max-w-2xl animate-in zoom-in-95 duration-200">
            <form onSubmit={(e) => {
              e.preventDefault();
              const formData = new FormData(e.currentTarget);
              const dados = {
                ...Object.fromEntries(formData.entries()),
                valor_atual: parseFloat(formData.get('valor_atual') as string),
                ativo: formData.get('ativo') === 'true'
              };
              saveMutation.mutate(dados as any);
            }}>
              <div className="p-6 border-b border-gray-100 flex justify-between items-center">
                <h2 className="text-xl font-semibold">{editingProc ? 'Editar' : 'Novo'} Procedimento</h2>
              </div>
              <CardContent className="p-6 grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="col-span-2">
                  <label className="text-sm font-medium mb-1 block">Nome do Procedimento</label>
                  <Input name="nome" defaultValue={editingProc?.nome} required />
                </div>
                <div>
                  <label className="text-sm font-medium mb-1 block">Categoria</label>
                  <Input name="categoria" defaultValue={editingProc?.categoria} required />
                </div>
                <div>
                  <label className="text-sm font-medium mb-1 block">Natureza</label>
                  <Select name="natureza" defaultValue={editingProc?.natureza || 'clinico'}>
                    <option value="clinico">Clínico</option>
                    <option value="protese">Prótese</option>
                  </Select>
                </div>
                <div>
                  <label className="text-sm font-medium mb-1 block">Valor (R$)</label>
                  <Input name="valor_atual" type="number" step="0.01" defaultValue={editingProc?.valor_atual} required />
                </div>
                <div>
                  <label className="text-sm font-medium mb-1 block">Status</label>
                  <Select name="ativo" defaultValue={editingProc ? (editingProc.ativo ? 'true' : 'false') : 'true'}>
                    <option value="true">Ativo</option>
                    <option value="false">Inativo</option>
                  </Select>
                </div>
              </CardContent>
              <div className="p-6 border-t border-gray-100 flex justify-end gap-3 bg-gray-50 rounded-b-2xl">
                <Button type="button" variant="outline" onClick={() => setModalOpen(false)}>
                  Cancelar
                </Button>
                <Button type="submit" disabled={saveMutation.isPending}>
                  {saveMutation.isPending ? <Loader2 className="w-4 h-4 mr-2 animate-spin" /> : null}
                  Salvar
                </Button>
              </div>
            </form>
          </Card>
        </div>
      )}
    </div>
  );
}
