import { useState } from 'react';
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { Plus, Search, Pencil, Trash2, Loader2 } from 'lucide-react';
import { api } from '../services/api';
import { useToast } from '../components/ui/toast';
import { getClinicaId } from '../lib/auth';
import { Button } from '../components/ui/button';
import { Input } from '../components/ui/input';
import { Card, CardContent } from '../components/ui/card';
import { Skeleton } from '../components/ui/skeleton';

interface Paciente {
  id: number;
  nome: string;
  cpf: string;
  telefone: string;
  email: string;
  cidade: string;
  estado: string;
}

export default function Pacientes() {
  const clinicaId = getClinicaId();
  const queryClient = useQueryClient();
  const { addToast } = useToast();
  
  const [busca, setBusca] = useState('');
  const [modalOpen, setModalOpen] = useState(false);
  const [editingPaciente, setEditingPaciente] = useState<Paciente | null>(null);

  const { data: pacientes, isLoading } = useQuery<Paciente[]>({
    queryKey: ['pacientes', clinicaId],
    queryFn: async () => {
      const response = await api.get(`/pacientes?clinica_id=${clinicaId}`);
      return response.data;
    },
  });

  const saveMutation = useMutation({
    mutationFn: async (dados: Partial<Paciente>) => {
      if (editingPaciente) {
        return api.put(`/pacientes/${editingPaciente.id}`, dados);
      }
      return api.post('/pacientes', { ...dados, clinica_id: clinicaId });
    },
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['pacientes'] });
      addToast(`Paciente ${editingPaciente ? 'atualizado' : 'cadastrado'} com sucesso!`);
      setModalOpen(false);
      setEditingPaciente(null);
    },
    onError: () => addToast('Erro ao salvar paciente', 'error'),
  });

  const deleteMutation = useMutation({
    mutationFn: async (id: number) => api.delete(`/pacientes/${id}`),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['pacientes'] });
      addToast('Paciente removido com sucesso!');
    },
    onError: () => addToast('Erro ao remover paciente', 'error'),
  });

  const filteredPacientes = pacientes?.filter(p => 
    p.nome.toLowerCase().includes(busca.toLowerCase()) || 
    p.cpf.includes(busca)
  );

  return (
    <div className="space-y-6 animate-in fade-in duration-500">
      <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Pacientes</h1>
          <p className="text-sm text-gray-500">Gerencie os pacientes da sua clínica.</p>
        </div>
        <Button onClick={() => { setEditingPaciente(null); setModalOpen(true); }}>
          <Plus className="w-5 h-5 mr-2" />
          Novo Paciente
        </Button>
      </div>

      <Card>
        <CardContent className="p-0">
          <div className="p-4 border-b border-gray-100 bg-gray-50/50 rounded-t-2xl">
            <div className="relative max-w-md">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400 w-5 h-5" />
              <Input
                placeholder="Buscar por nome ou CPF..."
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
                  <th className="px-6 py-4 font-medium">CPF</th>
                  <th className="px-6 py-4 font-medium">Contato</th>
                  <th className="px-6 py-4 font-medium">Localidade</th>
                  <th className="px-6 py-4 font-medium text-right">Ações</th>
                </tr>
              </thead>
              <tbody>
                {isLoading ? (
                  Array(5).fill(0).map((_, i) => (
                    <tr key={i} className="border-b border-gray-50">
                      <td className="px-6 py-4"><Skeleton className="h-4 w-32" /></td>
                      <td className="px-6 py-4"><Skeleton className="h-4 w-24" /></td>
                      <td className="px-6 py-4"><Skeleton className="h-4 w-28" /></td>
                      <td className="px-6 py-4"><Skeleton className="h-4 w-20" /></td>
                      <td className="px-6 py-4"><Skeleton className="h-8 w-16 ml-auto" /></td>
                    </tr>
                  ))
                ) : filteredPacientes?.length === 0 ? (
                  <tr>
                    <td colSpan={5} className="px-6 py-12 text-center text-gray-500">
                      Nenhum paciente encontrado.
                    </td>
                  </tr>
                ) : (
                  filteredPacientes?.map((paciente) => (
                    <tr key={paciente.id} className="bg-white border-b border-gray-50 hover:bg-brand-50/30 transition-colors">
                      <td className="px-6 py-4 font-medium text-gray-900">{paciente.nome}</td>
                      <td className="px-6 py-4 text-gray-600">{paciente.cpf}</td>
                      <td className="px-6 py-4 text-gray-600">
                        <div>{paciente.telefone}</div>
                        <div className="text-xs text-gray-400">{paciente.email}</div>
                      </td>
                      <td className="px-6 py-4 text-gray-600">{paciente.cidade} - {paciente.estado}</td>
                      <td className="px-6 py-4 text-right space-x-2">
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => { setEditingPaciente(paciente); setModalOpen(true); }}
                          className="text-brand-600 hover:text-brand-700 hover:bg-brand-100"
                        >
                          <Pencil className="w-4 h-4" />
                        </Button>
                        <Button
                          variant="ghost"
                          size="icon"
                          onClick={() => {
                            if (window.confirm('Deseja realmente remover este paciente?')) {
                              deleteMutation.mutate(paciente.id);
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
              const dados = Object.fromEntries(formData.entries());
              saveMutation.mutate(dados as any);
            }}>
              <div className="p-6 border-b border-gray-100 flex justify-between items-center">
                <h2 className="text-xl font-semibold">{editingPaciente ? 'Editar' : 'Novo'} Paciente</h2>
              </div>
              <CardContent className="p-6 grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="col-span-2 md:col-span-1">
                  <label className="text-sm font-medium mb-1 block">Nome Completo</label>
                  <Input name="nome" defaultValue={editingPaciente?.nome} required />
                </div>
                <div>
                  <label className="text-sm font-medium mb-1 block">CPF</label>
                  <Input name="cpf" defaultValue={editingPaciente?.cpf} required />
                </div>
                <div>
                  <label className="text-sm font-medium mb-1 block">Telefone</label>
                  <Input name="telefone" defaultValue={editingPaciente?.telefone} />
                </div>
                <div>
                  <label className="text-sm font-medium mb-1 block">E-mail</label>
                  <Input type="email" name="email" defaultValue={editingPaciente?.email} />
                </div>
                <div>
                  <label className="text-sm font-medium mb-1 block">Cidade</label>
                  <Input name="cidade" defaultValue={editingPaciente?.cidade} />
                </div>
                <div>
                  <label className="text-sm font-medium mb-1 block">Estado</label>
                  <Input name="estado" defaultValue={editingPaciente?.estado} maxLength={2} />
                </div>
              </CardContent>
              <div className="p-6 border-t border-gray-100 flex justify-end gap-3 bg-gray-50 rounded-b-2xl">
                <Button type="button" variant="outline" onClick={() => setModalOpen(false)}>
                  Cancelar
                </Button>
                <Button type="submit" disabled={saveMutation.isPending}>
                  {saveMutation.isPending ? <Loader2 className="w-4 h-4 mr-2 animate-spin" /> : null}
                  Salvar Paciente
                </Button>
              </div>
            </form>
          </Card>
        </div>
      )}
    </div>
  );
}
