import { BrowserRouter, Routes, Route } from 'react-router-dom';
import { useEffect } from 'react';
import AppShell from './components/layout/AppShell';
import DashboardPage from './pages/DashboardPage';
import SkillDetailPage from './pages/SkillDetailPage';
import ProjectDetailPage from './pages/ProjectDetailPage';
import StatusPage from './pages/StatusPage';
import { useSkillsStore } from './store';

export default function App() {
  const { fetchTags } = useSkillsStore();

  useEffect(() => {
    fetchTags();
  }, []);

  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<AppShell><DashboardPage /></AppShell>} />
        <Route path="/skill/:name" element={<AppShell><SkillDetailPage /></AppShell>} />
        <Route path="/project/:name" element={<AppShell><ProjectDetailPage /></AppShell>} />
        <Route path="/status" element={<AppShell><StatusPage /></AppShell>} />
      </Routes>
    </BrowserRouter>
  );
}
