import React, { useState, useEffect } from 'react';
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, PieChart, Pie, Cell } from 'recharts';
import { Users, Trophy, TrendingUp, BookOpen } from 'lucide-react';
import Card from '../components/Card';
import LoadingSpinner from '../components/LoadingSpinner';
import ErrorMessage from '../components/ErrorMessage';
import { StatsResponse } from '../types';

const Dashboard: React.FC = () => {
  const [stats, setStats] = useState<StatsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Mock data for static demo
  const mockStats: StatsResponse = {
    total_students: 85,
    average_score: 73.2,
    highest_score: 96,
    lowest_score: 42,
    topper: {
      student_id: "ST-001",
      total_score: 96
    },
    subject_averages: {
      math: 78.5,
      english: 72.8,
      science: 75.3,
      social: 69.7,
      general: 70.1
    },
    score_distribution: {
      "0-40": 3,
      "41-60": 12,
      "61-80": 45,
      "81-100": 25
    },
    exam_version_distribution: {
      "Version A": 42,
      "Version B": 43
    }
  };

  useEffect(() => {
    // Simulate loading for demo
    setTimeout(() => {
      setStats(mockStats);
      setLoading(false);
    }, 1000);
  }, [mockStats]);

  if (loading) {
    return (
      <div className="flex justify-center items-center h-64">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  if (error) {
    return <ErrorMessage message={error} />;
  }

  if (!stats) {
    return <ErrorMessage message="No statistics available" />;
  }

  const scoreDistributionData = Object.entries(stats.score_distribution).map(([range, count]) => ({
    range,
    count,
  }));

  const subjectData = [
    { subject: 'Math', score: stats.subject_averages.math },
    { subject: 'English', score: stats.subject_averages.english },
    { subject: 'Science', score: stats.subject_averages.science },
    { subject: 'Social', score: stats.subject_averages.social },
    { subject: 'General', score: stats.subject_averages.general },
  ];

  const examVersionData = Object.entries(stats.exam_version_distribution).map(([version, count]) => ({
    version: `Version ${version}`,
    count,
  }));

  const COLORS = ['#3B82F6', '#10B981', '#F59E0B', '#EF4444', '#8B5CF6'];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
        <p className="text-gray-600 mt-1">Overview of OMR evaluation system</p>
      </div>

      {/* Overview Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        <Card>
          <div className="flex items-center">
            <div className="p-2 bg-blue-100 rounded-lg">
              <Users className="w-6 h-6 text-blue-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Total Students</p>
              <p className="text-2xl font-bold text-gray-900">{stats.total_students}</p>
            </div>
          </div>
        </Card>

        <Card>
          <div className="flex items-center">
            <div className="p-2 bg-green-100 rounded-lg">
              <TrendingUp className="w-6 h-6 text-green-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Average Score</p>
              <p className="text-2xl font-bold text-gray-900">{stats.average_score.toFixed(1)}</p>
            </div>
          </div>
        </Card>

        <Card>
          <div className="flex items-center">
            <div className="p-2 bg-yellow-100 rounded-lg">
              <Trophy className="w-6 h-6 text-yellow-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Highest Score</p>
              <p className="text-2xl font-bold text-gray-900">{stats.highest_score}</p>
            </div>
          </div>
        </Card>

        <Card>
          <div className="flex items-center">
            <div className="p-2 bg-purple-100 rounded-lg">
              <BookOpen className="w-6 h-6 text-purple-600" />
            </div>
            <div className="ml-4">
              <p className="text-sm font-medium text-gray-600">Top Performer</p>
              <p className="text-lg font-bold text-gray-900">{stats.topper.student_id}</p>
              <p className="text-sm text-gray-600">Score: {stats.topper.total_score}</p>
            </div>
          </div>
        </Card>
      </div>

      {/* Charts Section */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Subject-wise Performance */}
        <Card>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Subject-wise Average Scores</h3>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={subjectData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="subject" />
                <YAxis domain={[0, 20]} />
                <Tooltip />
                <Bar dataKey="score" fill="#3B82F6" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>

        {/* Score Distribution */}
        <Card>
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Score Distribution</h3>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={scoreDistributionData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="range" />
                <YAxis />
                <Tooltip />
                <Bar dataKey="count" fill="#10B981" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </Card>
      </div>

      {/* Exam Version Distribution */}
      <Card>
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Exam Version Distribution</h3>
        <div className="h-80">
          <ResponsiveContainer width="100%" height="100%">
            <PieChart>
              <Pie
                data={examVersionData}
                cx="50%"
                cy="50%"
                labelLine={false}
                label={((entry: any) => `${entry.version}: ${entry.count} (${(entry.percent * 100).toFixed(0)}%)`) as any}
                outerRadius={80}
                fill="#8884d8"
                dataKey="count"
              >
                {examVersionData.map((entry, index) => (
                  <Cell key={`cell-${index}`} fill={COLORS[index % COLORS.length]} />
                ))}
              </Pie>
              <Tooltip />
            </PieChart>
          </ResponsiveContainer>
        </div>
      </Card>
    </div>
  );
};

export default Dashboard;