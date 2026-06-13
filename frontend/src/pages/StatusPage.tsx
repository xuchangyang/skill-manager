import { useEffect, useState } from 'react';
import { useSkillsStore } from '../store';
import { Spinner } from '../components/ui';

interface RepoStatus {
  name: string;
  branch: string | null;
  is_clean: boolean;
  uncommitted_files: number;
  ahead: number;
  behind: number;
  last_commit: string | null;
}

export default function StatusPage() {
  const { assets, fetchAssets } = useSkillsStore();
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    fetchAssets().finally(() => setLoading(false));
  }, []);

  const repos: RepoStatus[] = assets
    .filter((a) => a.git_status?.is_git_repo)
    .map((a) => ({
      name: a.name,
      branch: a.git_status!.branch,
      is_clean: a.git_status!.is_clean,
      uncommitted_files: a.git_status!.uncommitted_files,
      ahead: a.git_status!.ahead,
      behind: a.git_status!.behind,
      last_commit: a.git_status!.last_commit_message,
    }))
    .sort((a, b) => {
      const aScore = a.is_clean ? 1 : 0;
      const bScore = b.is_clean ? 1 : 0;
      return aScore - bScore;
    });

  const clean = repos.filter((r) => r.is_clean).length;
  const dirty = repos.filter((r) => !r.is_clean).length;

  if (loading) return <Spinner />;

  return (
    <div>
      <div className="mb-4">
        <h1 className="text-lg font-bold">Git Status</h1>
        <p className="text-sm text-gray-500">
          {repos.length} repos · <span className="text-green-500">{clean} clean</span> · <span className="text-yellow-500">{dirty} dirty</span>
        </p>
      </div>

      <div className="overflow-x-auto rounded-lg border border-gray-200 dark:border-gray-700">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-gray-200 bg-gray-50 text-xs uppercase text-gray-500 dark:border-gray-700 dark:bg-gray-800">
              <th className="px-4 py-3">Status</th>
              <th className="px-4 py-3">Name</th>
              <th className="px-4 py-3">Branch</th>
              <th className="px-4 py-3">Uncommitted</th>
              <th className="px-4 py-3">Ahead/Behind</th>
              <th className="px-4 py-3">Last Commit</th>
            </tr>
          </thead>
          <tbody>
            {repos.map((r) => (
              <tr key={r.name} className="border-b border-gray-100 hover:bg-gray-50 dark:border-gray-700 dark:hover:bg-gray-800">
                <td className="px-4 py-3">
                  <span className={`inline-block h-2.5 w-2.5 rounded-full ${r.is_clean ? 'bg-green-500' : 'bg-yellow-500'}`} />
                </td>
                <td className="px-4 py-3 font-medium">{r.name}</td>
                <td className="px-4 py-3 text-gray-500">{r.branch || '—'}</td>
                <td className="px-4 py-3">{r.uncommitted_files > 0 ? r.uncommitted_files : '—'}</td>
                <td className="px-4 py-3">
                  {r.ahead > 0 && <span className="text-blue-500">+{r.ahead} </span>}
                  {r.behind > 0 && <span className="text-red-500">-{r.behind}</span>}
                  {r.ahead === 0 && r.behind === 0 && '—'}
                </td>
                <td className="max-w-xs truncate px-4 py-3 text-gray-500">{r.last_commit || '—'}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
