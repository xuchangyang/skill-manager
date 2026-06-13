import type { Asset, AssetDetail, SearchResult, TagInfo } from '../types';

const BASE = '';

async function fetcher<T>(url: string, init?: RequestInit): Promise<T> {
  const res = await fetch(`${BASE}${url}`, {
    ...init,
    headers: { 'Content-Type': 'application/json', ...init?.headers },
  });
  if (!res.ok) throw new Error(`HTTP ${res.status}: ${res.statusText}`);
  return res.json();
}

export const api = {
  assets: {
    list(params?: { type?: string; tag?: string; search?: string; sort?: string }) {
      const q = new URLSearchParams();
      if (params?.type) q.set('type', params.type);
      if (params?.tag) q.set('tag', params.tag);
      if (params?.search) q.set('search', params.search);
      if (params?.sort) q.set('sort', params.sort);
      return fetcher<{ assets: Asset[]; total: number }>(`/api/assets?${q}`);
    },
    get(name: string) {
      return fetcher<AssetDetail>(`/api/assets/${encodeURIComponent(name)}`);
    },
    content(name: string, path = 'SKILL.md') {
      return fetcher<{ path: string; content: string; frontmatter: unknown; size: number }>(
        `/api/assets/${encodeURIComponent(name)}/content?path=${encodeURIComponent(path)}`
      );
    },
    addTag(name: string, tags: string[]) {
      return fetcher<{ name: string; tags: string[] }>(
        `/api/assets/${encodeURIComponent(name)}/tags`,
        { method: 'POST', body: JSON.stringify({ tags }) }
      );
    },
    removeTag(name: string, tag: string) {
      return fetcher<{ deleted: boolean }>(
        `/api/assets/${encodeURIComponent(name)}/tags/${encodeURIComponent(tag)}`,
        { method: 'DELETE' }
      );
    },
  },
  search(q: string, max = 30) {
    return fetcher<{ query: string; results: SearchResult[]; total: number }>(
      `/api/search?q=${encodeURIComponent(q)}&max_results=${max}`
    );
  },
  tags: {
    list() {
      return fetcher<{ tags: Record<string, TagInfo> }>('/api/tags');
    },
    create(name: string, color = '#6B7280') {
      return fetcher<TagInfo>('/api/tags', {
        method: 'POST',
        body: JSON.stringify({ name, color }),
      });
    },
    delete(name: string) {
      return fetcher<{ deleted: boolean }>(`/api/tags/${encodeURIComponent(name)}`, {
        method: 'DELETE',
      });
    },
  },
  status() {
    return fetcher<{ total_repos: number; clean: number; dirty: number }>('/api/status');
  },
  health() {
    return fetcher<{ status: string }>('/api/health');
  },
};
