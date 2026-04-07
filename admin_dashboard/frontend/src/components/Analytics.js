import React from 'react';
import { motion } from 'framer-motion';
import { UsersIcon, CalendarIcon, ChartBarIcon } from '@heroicons/react/outline';

const cardVariants = {
  hidden: { opacity: 0, y: 20 },
  visible: { opacity: 1, y: 0, transition: { duration: 0.4 } },
};

const Analytics = ({ stats }) => {
  const items = [
    { title: 'Total Candidates', value: stats.total, icon: UsersIcon, color: 'from-blue-500 to-blue-600' },
    { title: "Today's Registrations", value: stats.today, icon: CalendarIcon, color: 'from-green-500 to-green-600' },
    { title: 'This Month', value: stats.this_month, icon: ChartBarIcon, color: 'from-purple-500 to-purple-600' },
  ];

  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
      {items.map((item, idx) => (
        <motion.div
          key={idx}
          variants={cardVariants}
          initial="hidden"
          animate="visible"
          transition={{ delay: idx * 0.1 }}
          className={`bg-gradient-to-br ${item.color} rounded-2xl shadow-xl p-6 text-white transform hover:scale-105 transition duration-300`}
        >
          <div className="flex items-center justify-between">
            <div>
              <p className="text-sm opacity-90">{item.title}</p>
              <p className="text-3xl font-bold mt-2">{item.value}</p>
            </div>
            <item.icon className="h-10 w-10 opacity-80" />
          </div>
        </motion.div>
      ))}
    </div>
  );
};

export default Analytics;