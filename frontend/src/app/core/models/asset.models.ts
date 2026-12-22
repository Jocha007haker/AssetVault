export interface TagItem {
  id: number;
  name: string;
  color: string;
  asset_count: number;
}

export interface AssetItem {
  id: number;
  name: string;
  description: string;
  category: string;
  format: string;
  file_path: string;
  thumbnail_url: string;
  file_size_bytes: number;
  vertices: number;
  triangles: number;
  dimensions: string;
  preview_preset: string;
  is_favorite: boolean;
  created_at: string;
  updated_at: string;
  tags: TagItem[];
  collection_ids: number[];
}

export interface AssetListResponse {
  items: AssetItem[];
  total: number;
  page: number;
  page_size: number;
}

export interface CollectionItem {
  id: number;
  name: string;
  description: string;
  accent_color: string;
  asset_count: number;
  created_at: string;
}

export interface MaterialItem {
  id: number;
  name: string;
  shader_type: string;
  base_color: string;
  roughness: number;
  metallic: number;
  description: string;
  created_at: string;
}

export interface TextureItem {
  id: number;
  name: string;
  map_type: string;
  resolution: string;
  format: string;
  file_size_bytes: number;
  preview_color: string;
  created_at: string;
}

export interface FormatBreakdown {
  format: string;
  count: number;
  total_size_bytes: number;
}

export interface CategoryBreakdown {
  category: string;
  count: number;
}

export interface AnalyticsSummary {
  total_assets: number;
  total_collections: number;
  total_size_bytes: number;
  total_formats: number;
  total_favorites: number;
  total_materials: number;
  total_textures: number;
  formats: FormatBreakdown[];
  categories: CategoryBreakdown[];
}

export type NavSection =
  | 'dashboard'
  | 'assets'
  | 'collections'
  | 'favorites'
  | 'search'
  | 'tags'
  | 'materials'
  | 'textures'
  | 'models'
  | 'analytics'
  | 'settings';
