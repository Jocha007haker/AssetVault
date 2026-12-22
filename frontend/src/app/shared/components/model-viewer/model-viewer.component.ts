import {
  AfterViewInit,
  Component,
  ElementRef,
  Input,
  OnChanges,
  OnDestroy,
  SimpleChanges,
  ViewChild,
  signal,
} from '@angular/core';
import { CommonModule } from '@angular/common';
import * as THREE from 'three';
import { OrbitControls } from 'three/examples/jsm/controls/OrbitControls.js';
import { GLTFLoader } from 'three/examples/jsm/loaders/GLTFLoader.js';
import { OBJLoader } from 'three/examples/jsm/loaders/OBJLoader.js';
import { STLLoader } from 'three/examples/jsm/loaders/STLLoader.js';
import { PLYLoader } from 'three/examples/jsm/loaders/PLYLoader.js';

@Component({
  selector: 'app-model-viewer',
  standalone: true,
  imports: [CommonModule],
  template: `
    <div class="viewer-shell" [class.expanded]="isExpanded()">
      <div #canvasHost class="canvas-host"></div>

      <div class="viewer-badge">
        <span class="cube-tag">3D</span>
        <span>{{ format }}</span>
      </div>

      <div class="viewer-controls">
        <button type="button" class="ctrl-btn" (click)="toggleWireframe()" [class.active]="wireframe()" title="Toggle Wireframe">
          Wire
        </button>
        <button type="button" class="ctrl-btn" (click)="toggleRotate()" [class.active]="autoRotate()" title="Toggle Auto-Rotate">
          Spin
        </button>
        <button type="button" class="ctrl-btn" (click)="toggleExpand()" title="Toggle Fullscreen Preview">
          {{ isExpanded() ? '⤢' : '⤢' }}
        </button>
      </div>
    </div>
  `,
  styles: [`
    .viewer-shell {
      position: relative;
      width: 100%;
      height: 210px;
      border-radius: 12px;
      overflow: hidden;
      background: radial-gradient(circle at 50% 35%, #1d2b45 0%, #0b111d 75%);
      border: 1px solid rgba(148, 163, 184, 0.18);
    }
    .viewer-shell.expanded {
      position: fixed;
      inset: 28px;
      height: auto;
      z-index: 1200;
      box-shadow: 0 25px 80px rgba(0, 0, 0, 0.75);
    }
    .canvas-host {
      width: 100%;
      height: 100%;
      cursor: grab;
    }
    .canvas-host:active {
      cursor: grabbing;
    }
    .viewer-badge {
      position: absolute;
      top: 10px;
      left: 10px;
      display: inline-flex;
      align-items: center;
      gap: 6px;
      background: rgba(15, 23, 42, 0.78);
      border: 1px solid rgba(59, 130, 246, 0.4);
      padding: 3px 8px;
      border-radius: 8px;
      font-size: 11px;
      font-weight: 600;
      color: #cbd5e1;
      backdrop-filter: blur(6px);
    }
    .cube-tag {
      color: #60a5fa;
      font-weight: 800;
    }
    .viewer-controls {
      position: absolute;
      bottom: 10px;
      right: 10px;
      display: flex;
      gap: 6px;
    }
    .ctrl-btn {
      background: rgba(15, 23, 42, 0.8);
      border: 1px solid rgba(148, 163, 184, 0.25);
      color: #cbd5e1;
      font-size: 11px;
      font-weight: 600;
      padding: 4px 8px;
      border-radius: 7px;
      cursor: pointer;
      transition: all 0.15s ease;
    }
    .ctrl-btn:hover, .ctrl-btn.active {
      background: rgba(59, 130, 246, 0.28);
      border-color: #3b82f6;
      color: #ffffff;
    }
  `],
})
export class ModelViewerComponent implements AfterViewInit, OnChanges, OnDestroy {
  @ViewChild('canvasHost', { static: true }) canvasHost!: ElementRef<HTMLDivElement>;

  @Input() assetId: number | null = null;
  @Input() format = 'GLB';
  @Input() preset = 'cube';
  @Input() filePath = '';

  wireframe = signal(false);
  autoRotate = signal(true);
  isExpanded = signal(false);

  private scene!: THREE.Scene;
  private camera!: THREE.PerspectiveCamera;
  private renderer!: THREE.WebGLRenderer;
  private controls!: OrbitControls;
  private currentGroup: THREE.Object3D | null = null;
  private animFrameId = 0;
  private resizeObserver?: ResizeObserver;

  ngAfterViewInit(): void {
    this.initScene();
    this.loadModel();
    this.animate();
  }

  ngOnChanges(changes: SimpleChanges): void {
    if ((changes['assetId'] || changes['preset'] || changes['filePath']) && this.scene) {
      this.loadModel();
    }
  }

  ngOnDestroy(): void {
    cancelAnimationFrame(this.animFrameId);
    this.resizeObserver?.disconnect();
    this.controls?.dispose();
    this.renderer?.dispose();
  }

  toggleWireframe(): void {
    this.wireframe.update((v) => !v);
    this.applyWireframe(this.wireframe());
  }

  toggleRotate(): void {
    this.autoRotate.update((v) => !v);
    if (this.controls) {
      this.controls.autoRotate = this.autoRotate();
    }
  }

  toggleExpand(): void {
    this.isExpanded.update((v) => !v);
    setTimeout(() => this.handleResize(), 30);
  }

  private initScene(): void {
    const host = this.canvasHost.nativeElement;
    const width = host.clientWidth || 320;
    const height = host.clientHeight || 210;

    this.scene = new THREE.Scene();

    this.camera = new THREE.PerspectiveCamera(42, width / height, 0.1, 100);
    this.camera.position.set(2.4, 1.8, 2.8);

    this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
    this.renderer.setSize(width, height);
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    host.appendChild(this.renderer.domElement);

    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;
    this.controls.autoRotate = this.autoRotate();
    this.controls.autoRotateSpeed = 1.6;

    const ambient = new THREE.AmbientLight(0x93c5fd, 0.9);
    this.scene.add(ambient);

    const keyLight = new THREE.DirectionalLight(0xffffff, 1.8);
    keyLight.position.set(4, 6, 4);
    this.scene.add(keyLight);

    const rimLight = new THREE.DirectionalLight(0x3b82f6, 1.2);
    rimLight.position.set(-4, 2, -4);
    this.scene.add(rimLight);

    const grid = new THREE.GridHelper(6, 12, 0x3b82f6, 0x1e293b);
    grid.position.y = -0.9;
    this.scene.add(grid);

    this.resizeObserver = new ResizeObserver(() => this.handleResize());
    this.resizeObserver.observe(host);
  }

  private handleResize(): void {
    const host = this.canvasHost?.nativeElement;
    if (!host || !this.renderer || !this.camera) return;
    const width = host.clientWidth || 320;
    const height = host.clientHeight || 210;
    this.camera.aspect = width / height;
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(width, height);
  }

  private clearCurrent(): void {
    if (this.currentGroup) {
      this.scene.remove(this.currentGroup);
      this.currentGroup = null;
    }
  }

  private loadModel(): void {
    this.clearCurrent();

    const isUploadedFile = this.filePath && !this.filePath.includes('demo_sample_mesh') && this.assetId;
    if (isUploadedFile && this.assetId) {
      const url = `/api/v1/assets/${this.assetId}/download`;
      const fmt = this.format.toUpperCase();
      if (fmt === 'GLB' || fmt === 'GLTF') {
        new GLTFLoader().load(
          url,
          (gltf) => this.setNormalizedObject(gltf.scene),
          undefined,
          () => this.buildProceduralPreset()
        );
        return;
      }
      if (fmt === 'OBJ') {
        new OBJLoader().load(
          url,
          (obj) => this.setNormalizedObject(obj),
          undefined,
          () => this.buildProceduralPreset()
        );
        return;
      }
      if (fmt === 'STL') {
        new STLLoader().load(
          url,
          (geo) => {
            const mat = new THREE.MeshStandardMaterial({ color: 0x60a5fa, roughness: 0.35, metalness: 0.5 });
            this.setNormalizedObject(new THREE.Mesh(geo, mat));
          },
          undefined,
          () => this.buildProceduralPreset()
        );
        return;
      }
      if (fmt === 'PLY') {
        new PLYLoader().load(
          url,
          (geo) => {
            geo.computeVertexNormals();
            const mat = new THREE.MeshStandardMaterial({ color: 0x60a5fa, roughness: 0.4, metalness: 0.4 });
            this.setNormalizedObject(new THREE.Mesh(geo, mat));
          },
          undefined,
          () => this.buildProceduralPreset()
        );
        return;
      }
    }

    this.buildProceduralPreset();
  }

  private buildProceduralPreset(): void {
    const group = new THREE.Group();
    const metalMat = (color: number, roughness = 0.35, metalness = 0.65) =>
      new THREE.MeshStandardMaterial({ color, roughness, metalness });

    switch (this.preset) {
      case 'helmet': {
        const dome = new THREE.Mesh(new THREE.SphereGeometry(0.68, 28, 20, 0, Math.PI * 2, 0, Math.PI * 0.62), metalMat(0x55604d, 0.55, 0.25));
        const visor = new THREE.Mesh(new THREE.BoxGeometry(0.76, 0.26, 0.45), metalMat(0x111827, 0.15, 0.85));
        visor.position.set(0, 0.02, 0.42);
        const mount = new THREE.Mesh(new THREE.BoxGeometry(0.22, 0.18, 0.16), metalMat(0x334155, 0.4, 0.7));
        mount.position.set(0, 0.38, 0.56);
        group.add(dome, visor, mount);
        break;
      }
      case 'spaceship': {
        const fuselage = new THREE.Mesh(new THREE.ConeGeometry(0.42, 1.8, 8), metalMat(0x475569, 0.3, 0.8));
        fuselage.rotation.x = Math.PI / 2;
        const wings = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.07, 0.65), metalMat(0x3b82f6, 0.35, 0.7));
        wings.position.z = -0.15;
        const cockpit = new THREE.Mesh(new THREE.SphereGeometry(0.24, 16, 12), metalMat(0x38bdf8, 0.1, 0.9));
        cockpit.position.set(0, 0.2, 0.25);
        group.add(fuselage, wings, cockpit);
        break;
      }
      case 'sword': {
        const blade = new THREE.Mesh(new THREE.BoxGeometry(0.14, 1.5, 0.04), metalMat(0xcbd5e1, 0.2, 0.95));
        blade.position.y = 0.3;
        const guard = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.08, 0.1), metalMat(0xf59e0b, 0.3, 0.85));
        guard.position.y = -0.45;
        const hilt = new THREE.Mesh(new THREE.CylinderGeometry(0.04, 0.05, 0.35, 12), metalMat(0x451a03, 0.75, 0.1));
        hilt.position.y = -0.66;
        group.add(blade, guard, hilt);
        break;
      }
      case 'tech_crate': {
        const box = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.95, 1.1), metalMat(0x334155, 0.35, 0.75));
        const trim = new THREE.Mesh(new THREE.BoxGeometry(1.16, 0.12, 1.16), metalMat(0x3b82f6, 0.2, 0.9));
        group.add(box, trim);
        break;
      }
      case 'tree': {
        const trunk = new THREE.Mesh(new THREE.CylinderGeometry(0.12, 0.18, 0.9, 10), metalMat(0x5c4033, 0.9, 0.05));
        trunk.position.y = -0.35;
        const canopy = new THREE.Mesh(new THREE.DodecahedronGeometry(0.65, 1), metalMat(0x22c55e, 0.8, 0.05));
        canopy.position.y = 0.38;
        group.add(trunk, canopy);
        break;
      }
      case 'rock': {
        const rock = new THREE.Mesh(new THREE.DodecahedronGeometry(0.75, 1), metalMat(0x64748b, 0.88, 0.08));
        rock.scale.set(1.2, 0.85, 1.0);
        group.add(rock);
        break;
      }
      case 'lantern': {
        const frame = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.26, 0.85, 6), metalMat(0x1e293b, 0.4, 0.8));
        const core = new THREE.Mesh(new THREE.CylinderGeometry(0.18, 0.18, 0.55, 8), new THREE.MeshStandardMaterial({ color: 0xf59e0b, emissive: 0xf59e0b, emissiveIntensity: 0.7 }));
        group.add(frame, core);
        break;
      }
      default: {
        const mesh = new THREE.Mesh(new THREE.BoxGeometry(1.05, 1.05, 1.05), metalMat(0x3b82f6, 0.35, 0.65));
        group.add(mesh);
      }
    }

    this.setNormalizedObject(group);
  }

  private setNormalizedObject(obj: THREE.Object3D): void {
    const box = new THREE.Box3().setFromObject(obj);
    const size = box.getSize(new THREE.Vector3());
    const center = box.getCenter(new THREE.Vector3());
    const maxDim = Math.max(size.x, size.y, size.z) || 1;
    const scale = 1.6 / maxDim;

    obj.scale.multiplyScalar(scale);
    obj.position.sub(center.multiplyScalar(scale));
    this.currentGroup = obj;
    this.scene.add(obj);
    this.applyWireframe(this.wireframe());
  }

  private applyWireframe(enabled: boolean): void {
    if (!this.currentGroup) return;
    this.currentGroup.traverse((child) => {
      if ((child as THREE.Mesh).isMesh) {
        const mat = (child as THREE.Mesh).material;
        if (Array.isArray(mat)) {
          mat.forEach((m) => ((m as THREE.MeshStandardMaterial).wireframe = enabled));
        } else if (mat) {
          (mat as THREE.MeshStandardMaterial).wireframe = enabled;
        }
      }
    });
  }

  private animate = (): void => {
    this.animFrameId = requestAnimationFrame(this.animate);
    this.controls?.update();
    this.renderer?.render(this.scene, this.camera);
  };
}
