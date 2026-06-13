import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useSkillsStore } from '../store';
import { TypeBadge, GitBadge, ProjectTechBadge } from '../components/git';
import { Spinner, EmptyState, Badge } from '../components/ui';
import ReactMarkdown from 'react-markdown';

export default function ProjectDetailPage() {
  const { name } = useParams<{ name: string }>();
  const { selectedAsset, loading, fetchAssetDetail, tags, addAssetTag, removeAssetTag, fetchAssets } = useSkillsStore();
  const [newTag, setNewTag] = useState('');

  useEffect(() => {
    if (name) {
      fetchAssetDetail(name);
      // Also fetch all assets to find related skills
      fetchAssets();
    }
  }, [name]);

  if (loading && !selectedAsset) return <Spinner />;
  if (!selectedAsset) return <EmptyState icon="📦" title="Project not found" />;

  const assetTags = Object.entries(tags)
    .filter(([_, info]) => info.assets.includes(selectedAsset.name))
    .map(([name]) => name);

  async function handleAddTag() {
    if (!newTag.trim() || !name) return;
    await addAssetTag(name, newTag.trim());
    setNewTag('');
  }

  async function handleRemoveTag(tag: string) {
    if (!name) return;
    await removeAssetTag(name, tag);
  }

  return (
    <div className="flex h-full gap-6">
      {/* Side info */}
      <aside className="w-72 flex-shrink-0 space-y-4">
        <div>
          <Link to="/" className="text-xs text-blue-500 hover:underline">← Back</Link>
          <h1 className="mt-1 text-xl font-bold">{selectedAsset.name}</h1>
          <div className="mt-1 flex items-center gap-2">
            <TypeBadge type={selectedAsset.type} />
            <ProjectTechBadge type={selectedAsset.project_type} />
            <GitBadge status={selectedAsset.git_status} />
          </div>
        </div>

        {/* Skills in this project */}
        {selectedAsset.project_skills.length > 0 && (
          <div>
            <h3 className="mb-2 text-xs font-semibold text-gray-500">Associated Skills</h3>
            <div className="flex flex-wrap gap-1">
              {selectedAsset.project_skills.map((s) => (
                <Link key={s} to={`/skill/${encodeURIComponent(s)}`}>
                  <Badge color="#06B6D4">{s}</Badge>
                </Link>
              ))}
            </div>
          </div>
        )}

        {/* Git info */}
        {selectedAsset.git_status?.is_git_repo && (
          <div className="space-y-1 rounded-lg border border-gray-200 bg-gray-50 p-3 text-xs dark:border-gray-700 dark:bg-gray-800/50">
            <div><span className="font-medium text-gray-500">Branch:</span> {selectedAsset.git_status.branch}</div>
            <div><span className="font-medium text-gray-500">Status:</span> {selectedAsset.git_status.is_clean ? '✓ clean' : `⚠ ${selectedAsset.git_status.uncommitted_files} dirty`}</div>
            {selectedAsset.git_status.ahead > 0 && <div>Ahead: +{selectedAsset.git_status.ahead}</div>}
            {selectedAsset.git_status.behind > 0 && <div>Behind: -{selectedAsset.git_status.behind}</div>}
            {selectedAsset.git_status.last_commit_message && (
              <div>Last: {selectedAsset.git_status.last_commit_message}</div>
            )}
          </div>
        )}

        {/* Tags */}
        <div>
          <h3 className="mb-2 text-xs font-semibold text-gray-500">Tags</h3>
          <div className="flex flex-wrap gap-1">
            {assetTags.map((t) => (
              <Badge key={t} color="#8B5CF6" onClick={() => handleRemoveTag(t)}>
                {t} ✕
              </Badge>
            ))}
          </div>
          <div className="mt-2 flex gap-1">
            <input
              value={newTag}
              onChange={(e) => setNewTag(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && handleAddTag()}
              placeholder="Add tag..."
              className="flex-1 rounded border border-gray-200 px-2 py-1 text-xs outline-none focus:border-blue-400 dark:border-gray-600 dark:bg-gray-700"
            />
            <button
              onClick={handleAddTag}
              className="rounded bg-blue-500 px-2 py-1 text-xs text-white hover:bg-blue-600"
            >
              +
            </button>
          </div>
        </div>

        <div className="text-xs text-gray-400">
          {selectedAsset.file_count} files · {(selectedAsset.directory_size / 1024).toFixed(0)}KB
        </div>
      </aside>

      {/* Main — README preview */}
      <div className="flex-1 overflow-y-auto">
        <div className="rounded-lg border border-gray-200 bg-white p-6 dark:border-gray-700 dark:bg-gray-800">
          {selectedAsset.readme_preview ? (
            <div className="prose prose-sm max-w-none dark:prose-invert">
              <ReactMarkdown>{selectedAsset.readme_preview}</ReactMarkdown>
            </div>
          ) : (
            <p className="text-sm text-gray-400">No README available</p>
          )}
        </div>
      </div>
    </div>
  );
}
