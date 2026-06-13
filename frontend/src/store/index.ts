import { create } from 'zustand';
import type { Asset, AssetDetail, SearchResult, TagInfo } from '../types';
import { api } from '../api/client';

interface SkillsState {
  assets: Asset[];
  total: number;
  loading: boolean;
  error: string | null;
  selectedAsset: AssetDetail | null;
  searchResults: SearchResult[];
  searchQuery: string;
  tags: Record<string, TagInfo>;
  typeFilter: string | null;
  tagFilter: string | null;

  fetchAssets: () => Promise<void>;
  fetchAssetDetail: (name: string) => Promise<void>;
  search: (q: string) => Promise<void>;
  fetchTags: () => Promise<void>;
  createTag: (name: string, color?: string) => Promise<void>;
  deleteTag: (name: string) => Promise<void>;
  addAssetTag: (assetName: string, tag: string) => Promise<void>;
  removeAssetTag: (assetName: string, tag: string) => Promise<void>;
  setTypeFilter: (type: string | null) => void;
  setTagFilter: (tag: string | null) => void;
}

export const useSkillsStore = create<SkillsState>((set, get) => ({
  assets: [],
  total: 0,
  loading: false,
  error: null,
  selectedAsset: null,
  searchResults: [],
  searchQuery: '',
  tags: {},
  typeFilter: null,
  tagFilter: null,

  fetchAssets: async () => {
    set({ loading: true, error: null });
    try {
      const { typeFilter, tagFilter } = get();
      const params: Record<string, string> = {};
      if (typeFilter) params.type = typeFilter;
      if (tagFilter) params.tag = tagFilter;
      const data = await api.assets.list(params);
      set({ assets: data.assets, total: data.total, loading: false });
    } catch (e) {
      set({ error: String(e), loading: false });
    }
  },

  fetchAssetDetail: async (name) => {
    set({ loading: true, error: null });
    try {
      const data = await api.assets.get(name);
      set({ selectedAsset: data, loading: false });
    } catch (e) {
      set({ error: String(e), loading: false });
    }
  },

  search: async (q) => {
    if (!q.trim()) {
      set({ searchResults: [], searchQuery: '' });
      return;
    }
    set({ searchQuery: q });
    try {
      const data = await api.search(q);
      set({ searchResults: data.results });
    } catch (e) {
      set({ error: String(e) });
    }
  },

  fetchTags: async () => {
    try {
      const data = await api.tags.list();
      set({ tags: data.tags });
    } catch (e) {
      // ignore
    }
  },

  createTag: async (name, color) => {
    await api.tags.create(name, color);
    get().fetchTags();
  },

  deleteTag: async (name) => {
    await api.tags.delete(name);
    get().fetchTags();
  },

  addAssetTag: async (assetName, tag) => {
    await api.assets.addTag(assetName, [tag]);
    get().fetchTags();
    if (get().selectedAsset?.name === assetName) {
      get().fetchAssetDetail(assetName);
    }
    get().fetchAssets();
  },

  removeAssetTag: async (assetName, tag) => {
    await api.assets.removeTag(assetName, tag);
    get().fetchTags();
    if (get().selectedAsset?.name === assetName) {
      get().fetchAssetDetail(assetName);
    }
    get().fetchAssets();
  },

  setTypeFilter: (typeFilter) => {
    set({ typeFilter });
    get().fetchAssets();
  },

  setTagFilter: (tagFilter) => {
    set({ tagFilter });
    get().fetchAssets();
  },
}));

interface UiState {
  sidebarOpen: boolean;
  viewMode: 'grid' | 'list';
  toggleSidebar: () => void;
  setViewMode: (mode: 'grid' | 'list') => void;
}

export const useUiStore = create<UiState>((set) => ({
  sidebarOpen: true,
  viewMode: 'grid',
  toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
  setViewMode: (viewMode) => set({ viewMode }),
}));
