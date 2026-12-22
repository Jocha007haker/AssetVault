import { Injectable, inject } from '@angular/core';
import { HttpClient, HttpParams } from '@angular/common/http';
import { Observable } from 'rxjs';
import {
  AnalyticsSummary,
  AssetItem,
  AssetListResponse,
  CollectionItem,
  MaterialItem,
  TagItem,
  TextureItem,
} from '../models/asset.models';

@Injectable({ providedIn: 'root' })
export class AssetVaultApiService {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = '/api/v1';

  listAssets(filters: {
    q?: string;
    category?: string;
    format?: string;
    tag?: string;
    collection_id?: number;
    is_favorite?: boolean;
    sort?: string;
    page?: number;
    page_size?: number;
  }): Observable<AssetListResponse> {
    let params = new HttpParams();
    Object.entries(filters).forEach(([key, val]) => {
      if (val !== undefined && val !== null && val !== '') {
        params = params.set(key, String(val));
      }
    });
    return this.http.get<AssetListResponse>(`${this.baseUrl}/assets`, { params });
  }

  uploadAsset(formData: FormData): Observable<AssetItem> {
    return this.http.post<AssetItem>(`${this.baseUrl}/assets/upload`, formData);
  }

  toggleFavorite(assetId: number): Observable<AssetItem> {
    return this.http.post<AssetItem>(`${this.baseUrl}/assets/${assetId}/favorite`, {});
  }

  deleteAsset(assetId: number): Observable<void> {
    return this.http.delete<void>(`${this.baseUrl}/assets/${assetId}`);
  }

  getDownloadUrl(assetId: number): string {
    return `${this.baseUrl}/assets/${assetId}/download`;
  }

  listCollections(): Observable<CollectionItem[]> {
    return this.http.get<CollectionItem[]>(`${this.baseUrl}/collections`);
  }

  createCollection(payload: { name: string; description: string; accent_color: string }): Observable<CollectionItem> {
    return this.http.post<CollectionItem>(`${this.baseUrl}/collections`, payload);
  }

  addAssetToCollection(collectionId: number, assetId: number): Observable<AssetItem> {
    return this.http.post<AssetItem>(`${this.baseUrl}/collections/${collectionId}/assets/${assetId}`, {});
  }

  listTags(): Observable<TagItem[]> {
    return this.http.get<TagItem[]>(`${this.baseUrl}/tags`);
  }

  createTag(payload: { name: string; color: string }): Observable<TagItem> {
    return this.http.post<TagItem>(`${this.baseUrl}/tags`, payload);
  }

  listMaterials(): Observable<MaterialItem[]> {
    return this.http.get<MaterialItem[]>(`${this.baseUrl}/materials`);
  }

  createMaterial(payload: Partial<MaterialItem>): Observable<MaterialItem> {
    return this.http.post<MaterialItem>(`${this.baseUrl}/materials`, payload);
  }

  listTextures(): Observable<TextureItem[]> {
    return this.http.get<TextureItem[]>(`${this.baseUrl}/textures`);
  }

  createTexture(payload: Partial<TextureItem>): Observable<TextureItem> {
    return this.http.post<TextureItem>(`${this.baseUrl}/textures`, payload);
  }

  getAnalyticsSummary(): Observable<AnalyticsSummary> {
    return this.http.get<AnalyticsSummary>(`${this.baseUrl}/analytics/summary`);
  }
}
