import React from 'react';

const ContextMenu = ({ x, y, onClose, onDelete }) => {
  return (
    <div 
      className="absolute z-10 w-32 bg-white rounded-md shadow-lg"
      style={{ top: y, left: x }}
    >
      <ul className="py-1">
        <li 
          className="px-4 py-2 text-sm text-gray-700 hover:bg-gray-100 cursor-pointer"
          onClick={onDelete}
        >
          Delete
        </li>
      </ul>
    </div>
  );
};

export default ContextMenu;
