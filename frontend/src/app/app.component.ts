import { Component, HostListener, OnInit, computed, inject, signal } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { AssetVaultApiService } from './core/services/assetvault-api.service';
import {
  AnalyticsSummary,
  AssetItem,
  CollectionItem,
  MaterialItem,
  NavSection,
  TagItem,
  TextureItem,
} from './core/models/asset.models';
import { ModelViewerComponent } from './shared/components/model-viewer/model-viewer.component';

@Component({
  selector: 'app-root',
  standalone: true,
  imports: [CommonModule, FormsModule, ModelViewerComponent],
  templateUrl: './app.component.html',
  styleUrl: './app.component.css',
})
export class AppComponent implements OnInit {
  private readonly api = inject(AssetVaultApiService);

  activeNav = signal<NavSection>('dashboard');
  viewMode = signal<'grid' | 'list'>('grid');
  sortBy = signal<'newest' | 'oldest' | 'name' | 'size_desc'>('newest');
  searchQuery = signal('');
  selectedCategory = signal<string>('');
  selectedFormat = signal<string>('');
  selectedCollectionId = signal<number | null>(null);
  page = signal(1);
  pageSize = 10;

  assets = signal<AssetItem[]>([]);
  totalAssets = signal(0);
  selectedAsset = signal<AssetItem | null>(null);
  collections = signal<CollectionItem[]>([]);
  tags = signal<TagItem[]>([]);
  materials = signal<MaterialItem[]>([]);
  textures = signal<TextureItem[]>([]);
  analytics = signal<AnalyticsSummary | null>(null);

  loading = signal(false);
  toast = signal<string | null>(null);

  // Modals
  showUploadModal = signal(false);
  showCollectionModal = signal(false);
  showAssignCollectionModal = signal(false);

  // Upload form
  uploadName = '';
  uploadDescription = '';
  uploadCategory = 'Model';
  uploadTags = '';
  uploadFile: File | null = null;
  uploading = signal(false);

  // New collection form
  newCollectionName = '';
  newCollectionDesc = '';
  newCollectionColor = '#3b82f6';

  // New material / texture forms
  newMaterialName = '';
  newMaterialColor = '#60a5fa';
  newTextureName = '';
  newTextureMapType = 'Albedo';

  totalPages = computed(() => Math.max(1, Math.ceil(this.totalAssets() / this.pageSize)));
  showingRange = computed(() => {
    const total = this.totalAssets();
    if (total === 0) return '0 of 0';
    const start = (this.page() - 1) * this.pageSize + 1;
    const end = Math.min(this.page() * this.pageSize, total);
    return `${start}-${end} of ${total}`;
  });

  readonly navItems: { id: NavSection; label: string; icon: string }[] = [
    { id: 'dashboard', label: 'Dashboard', icon: 'home' },
    { id: 'assets', label: 'Assets', icon: 'cube' },
    { id: 'collections', label: 'Collections', icon: 'folder' },
    { id: 'favorites', label: 'Favorites', icon: 'star' },
    { id: 'search', label: 'Search', icon: 'search' },
    { id: 'tags', label: 'Tags', icon: 'tag' },
    { id: 'materials', label: 'Materials', icon: 'sphere' },
    { id: 'textures', label: 'Textures', icon: 'image' },
    { id: 'models', label: 'Models', icon: 'layers' },
    { id: 'analytics', label: 'Analytics', icon: 'chart' },
    { id: 'settings', label: 'Settings', icon: 'settings' },
  ];

  ngOnInit(): void {
    this.loadAll();
  }

  @HostListener('window:keydown', ['$event'])
  handleShortcut(event: KeyboardEvent): void {
    if ((event.ctrlKey || event.metaKey) && event.key.toLowerCase() === 'k') {
      event.preventDefault();
      const input = document.getElementById('global-search-input') as HTMLInputElement | null;
      input?.focus();
    }
  }

  loadAll(): void {
    this.loadAssets();
    this.loadCollections();
    this.loadTags();
    this.loadMaterials();
    this.loadTextures();
    this.loadAnalytics();
  }

  setNav(nav: NavSection): void {
    this.activeNav.set(nav);
    this.page.set(1);
    if (nav === 'models') {
      this.selectedCategory.set('Model');
    } else if (nav !== 'search') {
      this.selectedCategory.set('');
      this.selectedCollectionId.set(null);
    }
    this.loadAssets();
  }

  loadAssets(): void {
    this.loading.set(true);
    const isFav = this.activeNav() === 'favorites' ? true : undefined;
    this.api
      .listAssets({
        q: this.searchQuery() || undefined,
        category: this.selectedCategory() || undefined,
        format: this.selectedFormat() || undefined,
        collection_id: this.selectedCollectionId() ?? undefined,
        is_favorite: isFav,
        sort: this.sortBy(),
        page: this.page(),
        page_size: this.pageSize,
      })
      .subscribe({
        next: (res) => {
          this.assets.set(res.items);
          this.totalAssets.set(res.total);
          if (!this.selectedAsset() && res.items.length > 0) {
            this.selectedAsset.set(res.items[0]);
          } else if (this.selectedAsset()) {
            const refreshed = res.items.find((a) => a.id === this.selectedAsset()!.id);
            if (refreshed) this.selectedAsset.set(refreshed);
          }
          this.loading.set(false);
        },
        error: () => {
          this.loading.set(false);
          this.showToast('Unable to connect to AssetVault API');
        },
      });
  }

  loadCollections(): void {
    this.api.listCollections().subscribe((data) => this.collections.set(data));
  }

  loadTags(): void {
    this.api.listTags().subscribe((data) => this.tags.set(data));
  }

  loadMaterials(): void {
    this.api.listMaterials().subscribe((data) => this.materials.set(data));
  }

  loadTextures(): void {
    this.api.listTextures().subscribe((data) => this.textures.set(data));
  }

  loadAnalytics(): void {
    this.api.getAnalyticsSummary().subscribe((data) => this.analytics.set(data));
  }

  onSearchChange(): void {
    this.page.set(1);
    this.loadAssets();
  }

  onSortChange(sort: string): void {
    this.sortBy.set(sort as 'newest' | 'oldest' | 'name' | 'size_desc');
    this.page.set(1);
    this.loadAssets();
  }

  goToPage(nextPage: number): void {
    if (nextPage < 1 || nextPage > this.totalPages()) return;
    this.page.set(nextPage);
    this.loadAssets();
  }

  selectAsset(asset: AssetItem): void {
    this.selectedAsset.set(asset);
  }

  toggleFavorite(asset: AssetItem, event?: Event): void {
    event?.stopPropagation();
    this.api.toggleFavorite(asset.id).subscribe((updated) => {
      this.assets.update((list) => list.map((a) => (a.id === updated.id ? updated : a)));
      if (this.selectedAsset()?.id === updated.id) {
        this.selectedAsset.set(updated);
      }
      this.loadAnalytics();
      this.showToast(updated.is_favorite ? `Added "${updated.name}" to Favorites` : `Removed "${updated.name}" from Favorites`);
    });
  }

  downloadAsset(asset: AssetItem): void {
    window.open(this.api.getDownloadUrl(asset.id), '_blank');
  }

  deleteAsset(asset: AssetItem, event?: Event): void {
    event?.stopPropagation();
    this.api.deleteAsset(asset.id).subscribe(() => {
      if (this.selectedAsset()?.id === asset.id) {
        this.selectedAsset.set(null);
      }
      this.loadAll();
      this.showToast(`Deleted "${asset.name}"`);
    });
  }

  onFilePicked(event: Event): void {
    const input = event.target as HTMLInputElement;
    if (input.files && input.files.length > 0) {
      this.uploadFile = input.files[0];
      if (!this.uploadName) {
        this.uploadName = this.uploadFile.name.replace(/\.[^/.]+$/, '').replace(/[_-]+/g, ' ');
      }
    }
  }

  submitUpload(): void {
    if (!this.uploadFile || !this.uploadName.trim()) {
      this.showToast('Please select a 3D file and enter an asset name.');
      return;
    }
    this.uploading.set(true);
    const fd = new FormData();
    fd.append('file', this.uploadFile);
    fd.append('name', this.uploadName.trim());
    fd.append('description', this.uploadDescription.trim());
    fd.append('category', this.uploadCategory);
    fd.append('tags', this.uploadTags);

    this.api.uploadAsset(fd).subscribe({
      next: (created) => {
        this.uploading.set(false);
        this.showUploadModal.set(false);
        this.uploadName = '';
        this.uploadDescription = '';
        this.uploadTags = '';
        this.uploadFile = null;
        this.selectedAsset.set(created);
        this.loadAll();
        this.showToast(`Uploaded "${created.name}" successfully`);
      },
      error: (err) => {
        this.uploading.set(false);
        this.showToast(err?.error?.detail || 'Upload failed');
      },
    });
  }

  createCollection(): void {
    if (!this.newCollectionName.trim()) return;
    this.api
      .createCollection({
        name: this.newCollectionName.trim(),
        description: this.newCollectionDesc.trim(),
        accent_color: this.newCollectionColor,
      })
      .subscribe(() => {
        this.newCollectionName = '';
        this.newCollectionDesc = '';
        this.showCollectionModal.set(false);
        this.loadCollections();
        this.loadAnalytics();
        this.showToast('Collection created');
      });
  }

  openCollectionFilter(collectionId: number): void {
    this.selectedCollectionId.set(collectionId);
    this.activeNav.set('assets');
    this.page.set(1);
    this.loadAssets();
  }

  assignSelectedToCollection(collectionId: number): void {
    const asset = this.selectedAsset();
    if (!asset) return;
    this.api.addAssetToCollection(collectionId, asset.id).subscribe((updated) => {
      this.selectedAsset.set(updated);
      this.showAssignCollectionModal.set(false);
      this.loadCollections();
      this.showToast(`Added "${updated.name}" to collection`);
    });
  }

  addQuickMaterial(): void {
    if (!this.newMaterialName.trim()) return;
    this.api
      .createMaterial({
        name: this.newMaterialName.trim(),
        shader_type: 'PBR Metallic',
        base_color: this.newMaterialColor,
        roughness: 0.4,
        metallic: 0.6,
        description: 'Custom workspace material',
      })
      .subscribe(() => {
        this.newMaterialName = '';
        this.loadMaterials();
        this.loadAnalytics();
      });
  }

  addQuickTexture(): void {
    if (!this.newTextureName.trim()) return;
    this.api
      .createTexture({
        name: this.newTextureName.trim(),
        map_type: this.newTextureMapType,
        resolution: '2048x2048',
        format: 'PNG',
        file_size_bytes: 4_200_000,
        preview_color: '#3b82f6',
      })
      .subscribe(() => {
        this.newTextureName = '';
        this.loadTextures();
        this.loadAnalytics();
      });
  }

  formatBytes(bytes: number): string {
    if (!bytes) return '0 B';
    const units = ['B', 'KB', 'MB', 'GB'];
    const i = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
    const value = bytes / Math.pow(1024, i);
    return `${value >= 10 || i === 0 ? value.toFixed(0) : value.toFixed(1)} ${units[i]}`;
  }

  categoryBadgeClass(category: string): string {
    switch (category.toLowerCase()) {
      case 'environment':
        return 'badge-env';
      case 'nature':
        return 'badge-nature';
      case 'prop':
        return 'badge-prop';
      default:
        return 'badge-model';
    }
  }

  presetAccent(preset: string): string {
    const map: Record<string, string> = {
      helmet: '#64748b',
      spaceship: '#3b82f6',
      sword: '#a855f7',
      crate: '#d97706',
      tech_crate: '#06b6d4',
      arch: '#10b981',
      tree: '#22c55e',
      rock: '#94a3b8',
      plant: '#4ade80',
      lantern: '#f59e0b',
    };
    return map[preset] || '#3b82f6';
  }

  private showToast(message: string): void {
    this.toast.set(message);
    setTimeout(() => {
      if (this.toast() === message) this.toast.set(null);
    }, 3200);
  }
}
