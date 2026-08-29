# Project Structure

```
photo2print/
├── .github/                          # GitHub configuration
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   └── pull_request_template.md
│
├── app/                              # Main application
│   ├── main.py                       # FastAPI server and API endpoints
│   ├── pipeline.py                   # Hunyuan3D wrapper with mmgp optimization
│   ├── postprocess.py                # STL generation and mesh cleanup
│   └── static/                       # Web UI assets
│       ├── index.html                # Main web interface
│       └── vendor/                   # Third-party JS libraries
│           └── model-viewer.min.js
│
├── docs/                             # Documentation (optional)
│   ├── INSTALLATION.md
│   ├── API.md
│   ├── OPTIMIZATION.md
│   └── TROUBLESHOOTING.md
│
├── outputs/                          # Generated models (gitignored)
│   └── {task_id}/
│       ├── raw.glb                   # Raw AI output
│       ├── model.stl                 # Processed STL
│       ├── model.3mf                 # 3MF format
│       └── model.glb                 # GLB format
│
├── models/                           # Model cache (gitignored)
│   └── hunyuan3d/                    # Downloaded models (~7GB)
│
├── optimized/                        # Optimization outputs (gitignored)
│   ├── model_original.stl
│   ├── model_light.stl
│   ├── model_medium.stl
│   └── model_heavy.stl
│
├── tests/                            # Test suite
│   ├── test_pipeline.py
│   ├── test_postprocess.py
│   └── test_api.py
│
├── examples/                         # Example images
│   ├── single_view.jpg
│   └── multi_view/
│       ├── front.jpg
│       ├── back.jpg
│       ├── left.jpg
│       └── right.jpg
│
├── scripts/                          # Utility scripts
│   ├── download_models.py
│   └── benchmark.py
│
├── optimize_without_reference.py     # Quality enhancement tool
├── compare_models.py                 # Model comparison tool
├── auto_compare.py                   # Automatic comparison
├── gen_4view.py                      # Multi-view generator
├── blender_optimize_model.py         # Blender integration
│
├── requirements.txt                  # Production dependencies
├── requirements-dev.txt              # Development dependencies
│
├── .gitignore                        # Git ignore rules
├── .env.example                      # Environment variables template
│
├── README.md                         # Main documentation
├── LICENSE                           # MIT License
├── CONTRIBUTING.md                   # Contribution guidelines
├── CHANGELOG.md                      # Version history
│
├── start.bat                         # Windows startup script
└── run_optimization.ps1              # Optimization script

```

## Key Components

### Core Application (`app/`)

#### `main.py`
FastAPI server that provides:
- Web interface at `/`
- REST API at `/api/*`
- File serving for outputs
- Task management and progress tracking

**Key Endpoints**:
- `POST /api/generate` - Start model generation
- `GET /api/status/{task_id}` - Check generation status
- `GET /api/engine` - Check if engine is ready
- `GET /outputs/{task_id}/{filename}` - Download results

#### `pipeline.py`
Wraps Hunyuan3D-2.1 model with optimizations:
- mmgp memory management (Profile 2: HighRAM_LowVRAM)
- Pre-inference CUDA cache clearing
- CPU offloading for 8GB GPUs
- Configurable generation parameters

**Key Methods**:
- `generate_from_images()` - Main generation entry point
- `_load_pipeline()` - Model initialization with mmgp
- `_prepare_cond_images()` - Image preprocessing

#### `postprocess.py`
Converts raw GLB to print-ready STL:
- Smart axis rotation (Z-up for printing)
- Water-tight repair
- Mesh simplification
- Size normalization
- Base flattening

**Key Functions**:
- `postprocess()` - Main processing pipeline
- `keep_largest_component()` - Remove artifacts
- `voxel_remesh()` - Water-tight fallback
- `simplify()` - Face decimation

### Tools

#### `optimize_without_reference.py`
Standalone quality enhancement:
- Analyzes model quality
- Generates 4 optimization levels
- Laplacian smoothing
- Subdivision surface
- Topology cleanup

**Usage**:
```bash
python optimize_without_reference.py [model.stl]
```

#### `compare_models.py`
Compares AI output vs reference:
- Face count comparison
- Volume and area analysis
- Detail density metrics
- Similarity scoring

#### `gen_4view.py`
Generates additional views from single image (optional):
```bash
python gen_4view.py input.jpg --output views/
```

### Configuration

#### Environment Variables (`.env`)
```env
HY3D_STEPS=50          # Diffusion steps
HY3D_OCTREE=384        # Voxel resolution
HY3D_DUAL_GUIDANCE=0   # Dual guidance (0=off, saves VRAM)
```

#### Pipeline Parameters (`pipeline.py`)
```python
self.num_steps = 50              # Quality vs speed
self.octree_resolution = 384     # Detail vs VRAM
self.dual_guidance = False       # Quality vs VRAM
```

#### Post-processing (`postprocess.py`)
```python
max_faces = 500000              # Target face count
target_size_mm = 80             # Output size
flatten_percent = 0.02          # Base flattening
```

## Data Flow

```
1. User uploads images
   ↓
2. FastAPI receives request
   ↓
3. Images saved to temp directory
   ↓
4. pipeline.generate_from_images()
   ├── Load images
   ├── Preprocess (background removal, resize)
   ├── Run Hunyuan3D inference
   └── Save raw.glb
   ↓
5. postprocess()
   ├── Load raw.glb
   ├── Clean topology
   ├── Fix water-tight
   ├── Rotate to Z-up
   ├── Simplify mesh
   ├── Scale to target size
   └── Export STL/3MF/GLB
   ↓
6. Results available at /outputs/{task_id}/
   ↓
7. User downloads model
```

## Memory Management

### GPU Memory (VRAM)
```
Without mmgp: ~7.5GB peak
With mmgp:    ~6.0GB peak (-20%)

Breakdown:
- Model weights:     ~4.0GB (CPU offloaded)
- Activations:       ~1.5GB (temporary)
- CUDA overhead:     ~0.5GB
```

### System Memory (RAM)
```
Minimum:      16GB
Recommended:  32GB
With mmgp:    24GB pinned (model weights)
```

## Extension Points

### Adding New Models

1. Create model adapter in `pipeline.py`:
```python
class TrellisAdapter:
    def __init__(self):
        # Initialize model
        pass
    
    def generate(self, images):
        # Run inference
        return mesh
```

2. Register in `main.py`:
```python
@app.post("/api/generate")
async def generate(model: str = "hunyuan"):
    if model == "trellis":
        engine = TrellisAdapter()
    # ...
```

### Custom Post-processing

Add to `postprocess.py`:
```python
def add_custom_step(mesh: trimesh.Trimesh) -> trimesh.Trimesh:
    # Your processing logic
    return mesh

# Add to pipeline
def postprocess(...):
    # ...
    mesh = add_custom_step(mesh)
    # ...
```

### UI Customization

Edit `app/static/index.html`:
- Modify HTML structure
- Add CSS styling
- Extend JavaScript functionality

## Testing

```bash
# Run all tests
pytest tests/

# Run specific test
pytest tests/test_pipeline.py

# With coverage
pytest --cov=app tests/
```

## Deployment

### Local Development
```bash
python -m uvicorn app.main:app --reload
```

### Production
```bash
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1
```

### Docker (TODO)
```bash
docker build -t photo2print .
docker run -p 8000:8000 --gpus all photo2print
```

## Performance Tuning

### For Speed
```python
num_steps = 30              # Faster but less detail
octree_resolution = 256     # Lower resolution
```

### For Quality
```python
num_steps = 100             # Slower but better detail
octree_resolution = 512     # Higher resolution (needs more VRAM)
```

### For VRAM
```python
dual_guidance = False       # Save ~1GB
octree_resolution = 256     # Save ~0.5GB
```

## Troubleshooting

See [TROUBLESHOOTING.md](docs/TROUBLESHOOTING.md) for common issues and solutions.
