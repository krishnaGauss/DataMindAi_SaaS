import { create } from 'zustand';

const useMessageBoxStore = create((set, get) => ({
  isOpen: false,
  content: '',
  type: 'alert',
  callbacks: { onConfirm: () => {}, onCancel: () => {} },

  showMessageBox: (content, type = 'alert', onConfirm = () => {}, onCancel = () => {}) => {
    set({
      isOpen: true,
      content,
      type,
      callbacks: { onConfirm, onCancel },
    });
  },

  handleConfirm: () => {
    get().callbacks.onConfirm();
    set({ isOpen: false });
  },

  handleCancel: () => {
    get().callbacks.onCancel();
    set({ isOpen: false });
  },
}));

export default useMessageBoxStore;
