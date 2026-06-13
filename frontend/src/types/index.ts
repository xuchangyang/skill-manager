export type AssetType = 'project' | 'skill' | 'project_skill' | 'builtin';
export type ProjectType = 'python' | 'node' | 'rust' | 'go' | 'unknown';

export interface GitStatus {
  is_git_repo: boolean;
  branch: string | null;
  is_clean: boolean;
  ahead: number;
  behind: number;
  last_commit_message: string | null;
  last_commit_time: string | null;
  uncommitted_files: number;
  has_remote: boolean;
}

export interface SkillMetadata {
  name: string | null;
  description: string | null;
  version: string | null;
  author: string | null;
  license: string | null;
  framework: string | null;
  market: string | null;
  topics: string[];
  triggers: string[];
}

export interface FileNode {
  name: string;
  path: string;
  type: 'file' | 'dir';
  size: number;
  children?: FileNode[];
}

export interface Asset {
  name: string;
  type: AssetType;
  path: string;
  description: string;
  tags: string[];
  git_status: GitStatus | null;
  last_updated: string | null;
  file_count: number;
  directory_size: number;

  // Skill-specific
  skill_metadata: SkillMetadata | null;
  triggers: string[];

  // Project-specific
  project_type: ProjectType | null;
  has_readme: boolean;
  readme_preview: string | null;
  project_skills: string[];

  // Builtin-specific
  builtin_category: string | null;

  parent_project: string | null;
}

export interface SearchResult {
  asset_name: string;
  file_path: string;
  line: number;
  snippet: string;
  match_type: string;
}

export interface TagInfo {
  name: string;
  assets: string[];
  color: string;
}

export interface AssetDetail extends Asset {
  tags: string[];
  file_tree: FileNode[];
}
