import type { FC } from 'react';
import { Link } from 'react-router-dom';
import type { Asset } from '../../types';
import { TypeBadge, GitBadge, ProjectTechBadge } from '../git';

const AssetCard: FC<{ asset: Asset }> = ({ asset }) => {
  const typePath = asset.type === 'project' ? 'project' : 'skill';
  const desc = asset.description?.replace(/<[^>]+>/g, '').slice(0, 100) || '';
  const sizeStr = asset.directory_size > 0
    ? asset.directory_size > 1_000_000
      ? `${(asset.directory_size / 1_000_000).toFixed(1)}MB`
      : `${(asset.directory_size / 1_000).toFixed(0)}KB`
    : '';

  return (
    <Link
      to={`/${typePath}/${encodeURIComponent(asset.name)}`}
      className="group block rounded-xl border border-gray-200 bg-white p-4 shadow-sm transition-all hover:shadow-md hover:border-blue-200 dark:border-gray-700 dark:bg-gray-800"
    >
      <div className="flex items-start justify-between gap-2">
        <div className="flex items-center gap-2 min-w-0">
          <h3 className="truncate text-sm font-semibold text-gray-900 dark:text-gray-100">
            {asset.name}
          </h3>
          <TypeBadge type={asset.type} />
        </div>
        <GitBadge status={asset.git_status} />
      </div>

      {desc && (
        <p className="mt-2 line-clamp-2 text-xs text-gray-500 dark:text-gray-400">
          {desc}
        </p>
      )}

      <div className="mt-3 flex flex-wrap items-center gap-1.5">
        <ProjectTechBadge type={asset.project_type} />
        {asset.skill_metadata?.version && (
          <span className="rounded bg-gray-100 px-1.5 py-0.5 text-[10px] text-gray-500 dark:bg-gray-700">
            v{asset.skill_metadata.version}
          </span>
        )}
        {asset.project_skills.length > 0 && (
          <span className="rounded bg-blue-50 px-1.5 py-0.5 text-[10px] text-blue-600 dark:bg-blue-900/30 dark:text-blue-300">
            +{asset.project_skills.length} skill{asset.project_skills.length > 1 ? 's' : ''}
          </span>
        )}
        {sizeStr && (
          <span className="text-[10px] text-gray-400">{sizeStr}</span>
        )}
      </div>

      {asset.tags.length > 0 && (
        <div className="mt-2 flex flex-wrap gap-1">
          {asset.tags.slice(0, 3).map((t) => (
            <span
              key={t}
              className="rounded-full bg-purple-50 px-2 py-0.5 text-[10px] text-purple-600 dark:bg-purple-900/30 dark:text-purple-300"
            >
              {t}
            </span>
          ))}
          {asset.tags.length > 3 && (
            <span className="text-[10px] text-gray-400">+{asset.tags.length - 3}</span>
          )}
        </div>
      )}

      <div className="mt-2 flex items-center gap-3 text-[10px] text-gray-400">
        {asset.git_status?.branch && <span>⎇ {asset.git_status.branch}</span>}
        {asset.file_count > 0 && <span>{asset.file_count} files</span>}
      </div>
    </Link>
  );
};

export default AssetCard;
