import { useEffect } from 'react';
import { useSkillsStore, useUiStore } from '../store';
import AssetCard from '../components/skill/AssetCard';
import { Spinner, EmptyState, ErrorBoundaryFallback } from '../components/ui';

export default function DashboardPage() {
  const { assets, loading, error, fetchAssets, typeFilter } = useSkillsStore();
  const { viewMode, setViewMode } = useUiStore();

  useEffect(() => {
    fetchAssets();
  }, []);

  if (error) return <ErrorBoundaryFallback error={error} onRetry={fetchAssets} />;

  return (
    <div>
      <div className="mb-4 flex items-center justify-between">
        <div>
          <h1 className="text-lg font-bold">
            {typeFilter === 'project' ? 'Projects' : typeFilter === 'skill' ? 'Skills' : typeFilter === 'builtin' ? 'Built-in Skills' : 'All Assets'}
          </h1>
          <p className="text-sm text-gray-500">{assets.length} items</p>
        </div>
        <div className="flex gap-1 rounded-lg border border-gray-200 p-0.5">
          <button
            onClick={() => setViewMode('grid')}
            className={`rounded px-2 py-1 text-xs ${viewMode === 'grid' ? 'bg-gray-100 font-medium dark:bg-gray-700' : 'text-gray-500'}`}
          >
            ▦ Grid
          </button>
          <button
            onClick={() => setViewMode('list')}
            className={`rounded px-2 py-1 text-xs ${viewMode === 'list' ? 'bg-gray-100 font-medium dark:bg-gray-700' : 'text-gray-500'}`}
          >
            ☰ List
          </button>
        </div>
      </div>

      {loading && assets.length === 0 ? (
        <Spinner />
      ) : assets.length === 0 ? (
        <EmptyState icon="📭" title="No assets found" description="Try adjusting your filters" />
      ) : viewMode === 'grid' ? (
        <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {assets.map((a) => (
            <AssetCard key={`${a.type}-${a.name}`} asset={a} />
          ))}
        </div>
      ) : (
        <div className="space-y-1">
          {assets.map((a) => (
            <AssetCard key={`${a.type}-${a.name}`} asset={a} />
          ))}
        </div>
      )}
    </div>
  );
}
