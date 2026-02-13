import {create} from 'zustand';

const useAuthStore = create((set) => ({
  token: localStorage.getItem('jwtToken'),
  isLoggedIn: !!localStorage.getItem('jwtToken'),
  
  login: (newToken) => {
    localStorage.setItem('jwtToken', newToken);
    set({ token: newToken, isLoggedIn: true });
  },
  
  logout: () => {
    localStorage.removeItem('jwtToken');
    set({ token: null, isLoggedIn: false });
  },
}));

export default useAuthStore;
