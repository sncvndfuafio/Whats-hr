import React, { useState } from 'react';
import { motion, AnimatePresence } from 'framer-motion';
import { SearchIcon, PencilIcon, TrashIcon } from '@heroicons/react/outline';
import EditModal from './EditModal';

const TableView = ({ data, onUpdate, onDelete }) => {
  const [filter, setFilter] = useState({ name: '', supervisor: '', field: '' });
  const [editingRow, setEditingRow] = useState(null);

  const filteredData = data.filter(row => {
    return (
      (filter.name === '' || (row.Name && row.Name.toLowerCase().includes(filter.name.toLowerCase()))) &&
      (filter.supervisor === '' || (row.Supervisor && row.Supervisor.toLowerCase().includes(filter.supervisor.toLowerCase()))) &&
      (filter.field === '' || (row.Field && row.Field.toLowerCase().includes(filter.field.toLowerCase())))
    );
  });

  const handleSaveEdit = (updatedRow) => {
    onUpdate(editingRow, updatedRow);
    setEditingRow(null);
  };

  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.5, delay: 0.3 }}
      className="bg-white/5 backdrop-blur-sm rounded-2xl p-6 shadow-xl border border-white/10"
    >
      <div className="flex flex-col md:flex-row gap-4 mb-6">
        <div className="relative flex-1">
          <SearchIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
          <input
            placeholder="Filter by Name"
            value={filter.name}
            onChange={(e) => setFilter({ ...filter, name: e.target.value })}
            className="w-full pl-10 pr-4 py-2 bg-white/10 border border-white/20 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div className="relative flex-1">
          <SearchIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
          <input
            placeholder="Filter by Supervisor"
            value={filter.supervisor}
            onChange={(e) => setFilter({ ...filter, supervisor: e.target.value })}
            className="w-full pl-10 pr-4 py-2 bg-white/10 border border-white/20 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
        <div className="relative flex-1">
          <SearchIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
          <input
            placeholder="Filter by Field"
            value={filter.field}
            onChange={(e) => setFilter({ ...filter, field: e.target.value })}
            className="w-full pl-10 pr-4 py-2 bg-white/10 border border-white/20 rounded-lg text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          />
        </div>
      </div>

      <div className="overflow-x-auto">
        <table className="min-w-full divide-y divide-gray-700">
          <thead className="bg-white/5">
            <tr>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Name</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Field</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Supervisor</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Salary</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Commission</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Joining Date</th>
              <th className="px-6 py-3 text-left text-xs font-medium text-gray-300 uppercase tracking-wider">Actions</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-700">
            <AnimatePresence>
              {filteredData.map((row, idx) => (
                <motion.tr
                  key={idx}
                  initial={{ opacity: 0 }}
                  animate={{ opacity: 1 }}
                  exit={{ opacity: 0 }}
                  transition={{ duration: 0.2 }}
                  className="hover:bg-white/5 transition duration-150"
                >
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-white">{row.Name}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">{row.Field}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">{row.Supervisor}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">{row.Salary}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">{row.Commission}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-300">{row['Joining Date']}</td>
                  <td className="px-6 py-4 whitespace-nowrap text-sm">
                    <button
                      onClick={() => setEditingRow(idx)}
                      className="text-blue-400 hover:text-blue-300 mr-3 transition"
                    >
                      <PencilIcon className="h-5 w-5" />
                    </button>
                    <button
                      onClick={() => onDelete(idx)}
                      className="text-red-400 hover:text-red-300 transition"
                    >
                      <TrashIcon className="h-5 w-5" />
                    </button>
                  </td>
                </motion.tr>
              ))}
            </AnimatePresence>
          </tbody>
        </table>
      </div>

      <AnimatePresence>
        {editingRow !== null && (
          <EditModal
            rowData={filteredData[editingRow]}
            onSave={handleSaveEdit}
            onClose={() => setEditingRow(null)}
          />
        )}
      </AnimatePresence>
    </motion.div>
  );
};

export default TableView;