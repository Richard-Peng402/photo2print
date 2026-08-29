# Photo2Print

> AI-powered 3D model generation from photos. Generate printable 3D models from 2D images using Hunyuan3D-2.1.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.12+](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)
[![CUDA 12.8](https://img.shields.io/badge/CUDA-12.8-green.svg)](https://developer.nvidia.com/cuda-downloads)

Transform your photos into high-quality 3D printable models in minutes. Built on Tencent's Hunyuan3D-2.1, optimized for consumer GPUs (8GB+ VRAM).

![Demo](docs/demo.gif)

## ✨ Features

- 🎨 **Single or Multi-view Generation** - Generate from 1-4 photos
- 🚀 **8GB VRAM Optimization** - Runs on consumer GPUs with mmgp memory management
- 🔧 **Automatic Post-processing** - Water-tight, simplified, print-ready STL output
- 📊 **Web Interface** - Easy-to-use browser-based UI
- 🎯 **Smart Optimization** - Multiple quality levels (light/medium/heavy)
- 💾 **Multiple Formats** - Export to STL, 3MF, GLB

## 🎬 Quick Start

### Prerequisites

- Windows 10/11 or Linux
- NVIDIA GPU with 8GB+ VRAM
- Python 3.12+
- CUDA 12.8

### Installation

1. **Clone the repository**

```bash
git clone https://github.com/yourusername/photo2print.git
cd photo2print
```

2. **Create virtual environment**

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# Linux
source .venv/bin/activate
```

3. **Install dependencies**

```bash
pip install -r requirements.txt
```

4. **Download models** (first run only)

Models will be automatically downloaded from Hugging Face on first use (~7GB).

5. **Start the server**

```bash
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```

6. **Open your browser**

Navigate to http://127.0.0.1:8000

## 🎯 Usage

### Web Interface

1. Upload 1-4 photos of your object
2. Select view angles (front/back/left/right)
3. Click "Generate 3D Model"
4. Wait 8-13 minutes
5. Download your STL file

### Command Line

Generate from a single image:

```bash
python gen_4view.py input.jpg --output output_dir/
```

Optimize an existing model:

```bash
python optimize_without_reference.py outputs/task_id/model.stl
```

### API

```python
import requests

# Upload images
files = {
    'images': [
        ('images', open('front.jpg', 'rb')),
        ('images', open('back.jpg', 'rb')),
    ]
}
response = requests.post('http://localhost:8000/api/generate', files=files)
task_id = response.json()['task_id']

# Check status
status = requests.get(f'http://localhost:8000/api/status/{task_id}')

# Download result
model = requests.get(f'http://localhost:8000/outputs/{task_id}/model.stl')
```

## 🔧 Configuration

Edit `app/pipeline.py` to customize:

```python
# Generation quality
self.num_steps = 50              # Diffusion steps (30-100)
self.octree_resolution = 384     # Voxel resolution (256-512)

# Post-processing
max_faces = 500000               # Target face count
target_size_mm = 80              # Output size in mm
```

## 📊 Quality Levels

| Level | Faces | Time | Use Case |
|-------|-------|------|----------|
| **Original** | 40k | 8-13 min | Quick preview |
| **Light** | 160k | +30s | Fast printing |
| **Medium** ⭐ | 640k | +2 min | **Recommended** |
| **Heavy** | 2.5M | +5 min | Maximum detail |

## 🎨 Examples

### Single Image Generation

```bash
python gen_4view.py examples/gundam_front.jpg
```

Output: `outputs/task_id/model.stl`

### Multi-view Generation

Upload 4 photos from different angles for best results:
- Front view (0°)
- Back view (180°)
- Left side (90°)
- Right side (270°)

### Optimization

```bash
# Generate 4 quality levels
python optimize_without_reference.py outputs/task_id/model.stl

# Output:
# - model_original.stl (1.9 MB)
# - model_light.stl (7.6 MB)
# - model_medium.stl (30.6 MB) ⭐
# - model_heavy.stl (122 MB)
```

## 🛠️ Architecture

```
photo2print/
├── app/
│   ├── main.py              # FastAPI server
│   ├── pipeline.py          # Hunyuan3D wrapper with mmgp optimization
│   ├── postprocess.py       # STL generation and cleanup
│   └── static/              # Web UI
├── outputs/                 # Generated models
├── models/                  # Cached model weights
├── optimize_without_reference.py  # Quality enhancement tool
└── requirements.txt
```

### Key Components

1. **Hunyuan3D-2.1** - Base 3D generation model
2. **mmgp** - Memory management for 8GB GPUs
3. **trimesh** - Mesh processing and optimization
4. **FastAPI** - Web server and API

## 🚀 Performance

### Hardware Requirements

| Component | Minimum | Recommended |
|-----------|---------|-------------|
| GPU | RTX 3060 (8GB) | RTX 4070 (12GB) |
| RAM | 16GB | 32GB |
| Storage | 20GB | 50GB |

### Benchmarks

**RTX 5060 Laptop (8GB VRAM)**:
- Single image: 8-10 minutes
- Multi-view: 10-13 minutes
- Peak VRAM: ~6.0GB (with mmgp)
- Output quality: 80-90% professional level

## 📚 Documentation

- [Installation Guide](docs/INSTALLATION.md)
- [API Reference](docs/API.md)
- [Optimization Guide](docs/OPTIMIZATION.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)

## 🤝 Contributing

Contributions are welcome! Please read our [Contributing Guide](CONTRIBUTING.md).

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

### Third-party Licenses

- **Hunyuan3D-2.1**: [Tencent Hunyuan Community License](https://github.com/Tencent/Hunyuan3D-2)
- **mmgp**: MIT License
- **trimesh**: MIT License

## 🙏 Acknowledgments

- [Tencent Hunyuan3D-2](https://github.com/Tencent/Hunyuan3D-2) - Base 3D generation model
- [mmgp](https://github.com/deepbeepmeep/mmgp) - GPU memory optimization
- [Modly](https://github.com/lightningpixel/modly) - Inspiration and reference

## 📧 Contact

- **Issues**: [GitHub Issues](https://github.com/yourusername/photo2print/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/photo2print/discussions)

## 🗺️ Roadmap

- [ ] Support for more base models (Trellis, CRM, Wonder3D)
- [ ] Texture generation
- [ ] Batch processing
- [ ] Cloud deployment
- [ ] Docker support
- [ ] CLI improvements
- [ ] Better web UI with 3D preview

## ⭐ Star History

[![Star History Chart](https://api.star-history.com/svg?repos=yourusername/photo2print&type=Date)](https://star-history.com/#yourusername/photo2print&Date)

---

Made with ❤️ for the 3D printing community
