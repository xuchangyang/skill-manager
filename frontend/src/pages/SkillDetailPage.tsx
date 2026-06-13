import { useEffect, useState } from 'react';
import { useParams, Link } from 'react-router-dom';
import { useSkillsStore } from '../store';
import { api } from '../api/client';
import { TypeBadge, GitBadge } from '../components/git';
import { Spinner, EmptyState, Badge } from '../components/ui';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';

export default function SkillDetailPage() {
  const { name } = useParams<{ name: string }>();
  const { selectedAsset, loading, fetchAssetDetail, tags, addAssetTag, removeAssetTag } = useSkillsStore();
  const [content, setContent] = useState<string>('');
  const [contentLoading, setContentLoading] = useState(false);
  const [newTag, setNewTag] = useState('');

  useEffect(() => {
    if (name) {
      fetchAssetDetail(name);
      loadContent(name);
    }
  }, [name]);

  async function loadContent(assetName: string) {
    setContentLoading(true);
    try {
      const data = await api.assets.content(assetName);
      setContent(data.content);
    } catch {
      setContent('# No content\n*Failed to load SKILL.md*');
    }
    setContentLoading(false);
  }

  if (loading && !selectedAsset) return <Spinner />;
  if (!selectedAsset) return <EmptyState icon="🔍" title="Asset not found" />;

  const isProject = selectedAsset.type === 'project';
  const meta = selectedAsset.skill_metadata;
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
            <GitBadge status={selectedAsset.git_status} />
          </div>
        </div>

        {meta && (
          <div className="space-y-2 rounded-lg border border-gray-200 bg-gray-50 p-3 text-xs dark:border-gray-700 dark:bg-gray-800/50">
            {meta.version && <div><span className="font-medium text-gray-500">Version:</span> {meta.version}</div>}
            {meta.author && <div><span className="font-medium text-gray-500">Author:</span> {meta.author}</div>}
            {meta.framework && <div><span className="font-medium text-gray-500">Framework:</span> {meta.framework}</div>}
            {meta.license && <div><span className="font-medium text-gray-500">License:</span> {meta.license}</div>}
            {meta.triggers && meta.triggers.length > 0 && (
              <div>
                <span className="font-medium text-gray-500">Triggers:</span>
                <div className="mt-1 flex flex-wrap gap-1">
                  {meta.triggers.slice(0, 5).map((t, i) => (
                    <Badge key={i} color="#8B5CF6">{t}</Badge>
                  ))}
                </div>
              </div>
            )}
            {meta.topics && meta.topics.length > 0 && (
              <div>
                <span className="font-medium text-gray-500">Topics:</span>
                <div className="mt-1 flex flex-wrap gap-1">
                  {meta.topics.map((t, i) => (
                    <Badge key={i} color="#3B82F6">{t}</Badge>
                  ))}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Git info */}
        {selectedAsset.git_status?.is_git_repo && (
          <div className="space-y-1 rounded-lg border border-gray-200 bg-gray-50 p-3 text-xs dark:border-gray-700 dark:bg-gray-800/50">
            <div><span className="font-medium text-gray-500">Branch:</span> {selectedAsset.git_status.branch}</div>
            <div><span className="font-medium text-gray-500">Status:</span> {selectedAsset.git_status.is_clean ? '✓ clean' : `⚠ ${selectedAsset.git_status.uncommitted_files} dirty`}</div>
            {selectedAsset.git_status.ahead > 0 && <div><span className="font-medium text-gray-500">Ahead:</span> +{selectedAsset.git_status.ahead}</div>}
            {selectedAsset.git_status.behind > 0 && <div><span className="font-medium text-gray-500">Behind:</span> -{selectedAsset.git_status.behind}</div>}
            {selectedAsset.git_status.last_commit_message && (
              <div><span className="font-medium text-gray-500">Last:</span> {selectedAsset.git_status.last_commit_message}</div>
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

        {/* Project info */}
        {selectedAsset.parent_project && (
          <div className="text-xs text-gray-500">
            Part of <Link to={`/project/${encodeURIComponent(selectedAsset.parent_project)}`} className="text-blue-500 hover:underline">{selectedAsset.parent_project}</Link>
          </div>
        )}
        {selectedAsset.project_skills.length > 0 && (
          <div>
            <h3 className="mb-1 text-xs font-semibold text-gray-500">Project Skills</h3>
            <div className="flex flex-wrap gap-1">
              {selectedAsset.project_skills.map((s) => (
                <Link key={s} to={`/skill/${encodeURIComponent(s)}`}>
                  <Badge color="#06B6D4">{s}</Badge>
                </Link>
              ))}
            </div>
          </div>
        )}

        {/* File info */}
        <div className="text-xs text-gray-400">
          {selectedAsset.file_count} files
          {selectedAsset.directory_size > 0 && ` · ${(selectedAsset.directory_size / 1024).toFixed(0)}KB`}
        </div>
      </aside>

      {/* Main content - rendered SKILL.md */}
      <div className="flex-1 overflow-y-auto">
        <div className="rounded-lg border border-gray-200 bg-white p-6 dark:border-gray-700 dark:bg-gray-800">
          {contentLoading ? (
            <Spinner />
          ) : (
            <div className="prose prose-sm max-w-none dark:prose-invert">
              <ReactMarkdown remarkPlugins={[remarkGfm]}>
                {content || '# Loading...'}
              </ReactMarkdown>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
