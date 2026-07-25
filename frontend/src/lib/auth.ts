export interface UserInfo {
  id: number;
  clinica_id: number;
  nome: string;
  perfil: string;
}

export function getUserInfo(): UserInfo | null {
  const token = localStorage.getItem('token');
  if (!token) return null;
  try {
    const payload = JSON.parse(atob(token.split('.')[1]));
    return {
      id: parseInt(payload.sub),
      clinica_id: payload.clinica_id,
      nome: payload.nome,
      perfil: payload.perfil,
    };
  } catch {
    return null;
  }
}

export function getClinicaId(): number {
  const user = getUserInfo();
  return user?.clinica_id ?? 1;
}
