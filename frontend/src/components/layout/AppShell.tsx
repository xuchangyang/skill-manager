import type { FC, ReactNode } from 'react';
import { Link, useLocation } from 'react-router-dom';
import { useSkillsStore, useUiStore } from '../../store';

const AppShell: FC<{ children: ReactNode }> = ({ children }) => {
  const { sidebarOpen, toggleSidebar } = useUiStore();
  const { tags, fetchTags, typeFilter, setTypeFilter, tagFilter, setTagFilter } = useSkillsStore();
  const location = useLocation();

  const typeOptions = [
    { value: null, label: 'All', icon: '📋' },
    { value: 'project', label: 'Projects', icon: '📦' },
    { value: 'skill', label: 'Skills', icon: '🔧' },
    { value: 'builtin', label: 'Built-in', icon: '⚙️' },
  ];

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <aside
        className={`flex-shrink-0 border-r border-gray-200 bg-white transition-all duration-200 dark:border-gray-700 dark:bg-gray-900 ${
          sidebarOpen ? 'w-64' : 'w-0 overflow-hidden'
        }`}
      >
        <div className="flex h-full flex-col p-4">
          {/* Logo */}
          <Link to="/" className="mb-6 flex items-center gap-2">
            <span className="text-xl">🔧</span>
            <span className="text-base font-bold">Skill Manager</span>
          </Link>

          {/* Nav */}
          <nav className="mb-6 space-y-1">
            <Link
              to="/"
              className={`block rounded-lg px-3 py-2 text-sm ${
                location.pathname === '/' ? 'bg-blue-50 text-blue-600 dark:bg-blue-900/30' : 'text-gray-600 hover:bg-gray-50 dark:text-gray-400'
              }`}
            >
              📊 Dashboard
            </Link>
            <Link
              to="/status"
              className={`block rounded-lg px-3 py-2 text-sm ${
                location.pathname === '/status' ? 'bg-blue-50 text-blue-600 dark:bg-blue-900/30' : 'text-gray-600 hover:bg-gray-50 dark:text-gray-400'
              }`}
            >
              📈 Git Status
            </Link>
          </nav>

          {/* Type Filter */}
          <div className="mb-4">
            <h4 className="mb-2 text-xs font-semibold uppercase text-gray-400">Type</h4>
            <div className="space-y-1">
              {typeOptions.map((opt) => (
                <button
                  key={opt.label}
                  onClick={() => setTypeFilter(opt.value)}
                  className={`block w-full rounded-lg px-3 py-1.5 text-left text-sm ${
                    typeFilter === opt.value ? 'bg-gray-100 font-medium text-gray-900 dark:bg-gray-700' : 'text-gray-500 hover:bg-gray-50 dark:text-gray-400'
                  }`}
                >
                  {opt.icon} {opt.label}
                </button>
              ))}
            </div>
          </div>

          {/* Tag Filter */}
          <div className="flex-1 overflow-y-auto">
            <h4 className="mb-2 text-xs font-semibold uppercase text-gray-400">Tags</h4>
            {Object.keys(tags).length === 0 ? (
              <p className="text-xs text-gray-400">No tags yet</p>
            ) : (
              <div className="space-y-1">
                <button
                  onClick={() => setTagFilter(null)}
                  className={`block w-full rounded-lg px-3 py-1.5 text-left text-sm ${
                    !tagFilter ? 'bg-gray-100 font-medium text-gray-900 dark:bg-gray-700' : 'text-gray-500 hover:bg-gray-50 dark:text-gray-400'
                  }`}
                >
                  🏷️ All tags
                </button>
                {Object.entries(tags).map(([name, info]) => (
                  <button
                    key={name}
                    onClick={() => setTagFilter(name)}
                    className={`block w-full rounded-lg px-3 py-1.5 text-left text-sm ${
                      tagFilter === name ? 'bg-gray-100 font-medium dark:bg-gray-700' : 'text-gray-500 hover:bg-gray-50 dark:text-gray-400'
                    }`}
                    style={tagFilter === name ? { color: info.color } : {}}
                  >
                    <span
                      className="mr-1.5 inline-block h-2 w-2 rounded-full"
                      style={{ backgroundColor: info.color }}
                    />
                    {name}
                    <span className="ml-1 text-xs text-gray-400">({info.assets.length})</span>
                  </button>
                ))}
              </div>
            )}
          </div>
        </div>
      </aside>

      {/* Main */}
      <main className="flex flex-1 flex-col overflow-hidden">
        {/* Top bar */}
        <header className="flex h-12 items-center gap-3 border-b border-gray-200 bg-white px-4 dark:border-gray-700 dark:bg-gray-900">
          <button
            onClick={toggleSidebar}
            className="rounded p-1 text-gray-500 hover:bg-gray-100 dark:hover:bg-gray-700"
            title="Toggle sidebar"
          >
            <svg className="h-5 w-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M4 6h16M4 12h16M4 18h16" />
            </svg>
          </button>

          <SearchBar />
        </header>

        <div className="flex-1 overflow-y-auto p-4">
          {children}
        </div>
      </main>
    </div>
  );
};

const SearchBar: FC = () => {
  const { search, searchResults, setTypeFilter } = useSkillsStore();
  const navigate = (path: string) => { window.location.pathname = path; };

  return (
    <div className="relative flex-1 max-w-md">
      <input
        type="text"
        placeholder="Search assets..."
        onChange={(e) => search(e.target.value)}
        className="w-full rounded-lg border border-gray-200 bg-gray-50 px-3 py-1.5 text-sm outline-none focus:border-blue-400 focus:bg-white dark:border-gray-600 dark:bg-gray-800 dark:focus:bg-gray-700"
      />
      {searchResults.length > 0 && (
        <div className="absolute left-0 right-0 top-full z-20 mt-1 max-h-80 overflow-y-auto rounded-lg border border-gray-200 bg-white shadow-lg dark:border-gray-700 dark:bg-gray-800">
          {searchResults.slice(0, 10).map((r, i) => (
            <div
              key={i}
              className="cursor-pointer border-b border-gray-100 px-3 py-2 text-xs hover:bg-gray-50 dark:border-gray-700 dark:hover:bg-gray-700"
              onClick={() => {
                setTypeFilter(null);
                navigate(`/skill/${encodeURIComponent(r.asset_name)}`);
              }}
            >
              <span className="font-medium text-gray-900 dark:text-gray-100">{r.asset_name}</span>
              <span className="ml-2 text-gray-400">line {r.line}</span>
              <p className="mt-0.5 truncate text-gray-500">{r.snippet}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};

export default AppShell;
