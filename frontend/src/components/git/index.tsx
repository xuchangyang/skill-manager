import type { FC } from 'react';
import type { AssetType, GitStatus } from '../../types';

const TYPE_CONFIG: Record<string, { icon: string; label: string; color: string }> = {
  project: { icon: '📦', label: 'Project', color: '#3B82F6' },
  skill: { icon: '🔧', label: 'Skill', color: '#8B5CF6' },
  project_skill: { icon: '🔩', label: 'P-Skill', color: '#06B6D4' },
  builtin: { icon: '⚙️', label: 'Built-in', color: '#6B7280' },
};

export const TypeBadge: FC<{ type: AssetType }> = ({ type }) => {
  const cfg = TYPE_CONFIG[type] || TYPE_CONFIG.builtin;
  return (
    <span
      className="inline-flex items-center gap-1 rounded-md px-2 py-0.5 text-xs font-medium"
      style={{ backgroundColor: cfg.color + '18', color: cfg.color }}
    >
      {cfg.icon} {cfg.label}
    </span>
  );
};

export const GitBadge: FC<{ status: GitStatus | null }> = ({ status }) => {
  if (!status || !status.is_git_repo) {
    return <span className="text-xs text-gray-400">—</span>;
  }
  if (status.is_clean && status.ahead === 0 && status.behind === 0) {
    return <span className="text-xs text-green-500">✓ clean</span>;
  }
  const parts: string[] = [];
  if (status.uncommitted_files > 0) parts.push(`~${status.uncommitted_files}`);
  if (status.ahead > 0) parts.push(`↑${status.ahead}`);
  if (status.behind > 0) parts.push(`↓${status.behind}`);
  const color = status.behind > 0 ? '#ef4444' : status.uncommitted_files > 0 ? '#eab308' : '#3b82f6';
  return <span className="text-xs" style={{ color }}>⚠ {parts.join(' ')}</span>;
};

export const ProjectTechBadge: FC<{ type: string | null }> = ({ type }) => {
  if (!type || type === 'unknown') return null;
  const colors: Record<string, string> = {
    python: '#3776AB',
    node: '#339933',
    rust: '#DEA584',
    go: '#00ADD8',
  };
  return (
    <span
      className="inline-flex items-center rounded px-1.5 py-0.5 text-[10px] font-medium uppercase"
      style={{ backgroundColor: (colors[type] || '#666') + '18', color: colors[type] || '#666' }}
    >
      {type}
    </span>
  );
};
