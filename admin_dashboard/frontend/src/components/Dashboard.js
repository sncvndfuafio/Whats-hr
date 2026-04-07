import React, { useState, useEffect, useCallback } from 'react';
import { motion } from 'framer-motion';
import axios from 'axios';
import Analytics from './Analytics';
import Charts from './Charts';
import TableView from './TableView';

const Dashboard = ({ apiBase }) => {
  const [candidates, setCandidates] = useState([]);
  const [stats, setStats] = useState({ total: 0, today: 0, this_month: 0 });
  const [loading, setLoading] = useState(true);

  const fetchData = useCallback(async () => {
    try {
      const [candidatesRes, statsRes] = await Promise.all([
        axios.get(`${apiBase}/candidates`),
        axios.get(`${apiBase}/stats`),
      ]);
      setCandidates(candidatesRes.data);
      setStats(statsRes.data);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  }, [apiBase]);

  useEffect(() => {
    fetchData();
  }, [fetchData]);

  const handleUpdate = async (rowId, updatedData) => {
    try {
      await axios.put(`${apiBase}/update/${rowId}`, updatedData);
      fetchData();
    } catch (err) {
      console.error(err);
    }
  };

  const handleDelete = async (rowId) => {
    if (window.confirm('Are you sure you want to delete this record?')) {
      try {
        await axios.delete(`${apiBase}/delete/${rowId}`);
        fetchData();
      } catch (err) {
        console.error(err);
      }
    }
  };

  if (loading) {
    return (
      <div className="flex justify-center items-center h-screen">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-blue-500"></div>
      </div>
    );
  }

  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      transition={{ duration: 0.5 }}
      className="min-h-screen bg-gradient-to-br from-gray-900 via-gray-800 to-black p-6"
    >
      <div className="max-w-7xl mx-auto">
        <h1 className="text-4xl font-bold text-white mb-8 bg-clip-text text-transparent bg-gradient-to-r from-blue-400 to-purple-400">
          Admin Dashboard
        </h1>
        <Analytics stats={stats} />
        <Charts candidates={candidates} />
        <TableView data={candidates} onUpdate={handleUpdate} onDelete={handleDelete} />
      </div>
    </motion.div>
  );
};

export default Dashboard;