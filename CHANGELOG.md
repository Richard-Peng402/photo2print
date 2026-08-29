# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- Docker support
- Cloud deployment guide
- Batch processing API
- Support for Trellis and CRM models
- Texture generation
- Advanced post-processing options

## [1.0.0] - 2026-08-28

### Added
- 🎉 Initial release
- Single and multi-view 3D model generation from photos
- Hunyuan3D-2.1 integration with mmgp optimization
- 8GB VRAM support (RTX 3060 and above)
- Web interface with real-time progress tracking
- Automatic post-processing (water-tight, simplified, print-ready)
- Multiple export formats (STL, 3MF, GLB)
- Quality optimization tool with 4 levels (original/light/medium/heavy)
- FastAPI-based REST API
- Comprehensive documentation

### Features

#### Core Generation
- **Single Image Mode**: Generate 3D models from a single photo
- **Multi-view Mode**: Use 2-4 photos for better accuracy
- **Smart Preprocessing**: Automatic background removal and image optimization
- **50-step Sampling**: High-quality diffusion sampling (configurable)
- **384³ Resolution**: Balanced quality and performance

#### Memory Optimization
- **mmgp Integration**: Profile 2 (HighRAM_LowVRAM) for 8GB GPUs
- **Inference Cleanup**: Pre-inference memory clearing to prevent artifacts
- **CPU Offloading**: Automatic model offloading to save VRAM
- **~6GB Peak VRAM**: Down from 7.5GB without optimization (-20%)

#### Post-processing
- **Smart Axis Detection**: Automatic rotation to Z-up for printing
- **Water-tight Fixing**: Automatic hole filling and manifold repair
- **Face Simplification**: Configurable target face count (default: 500k max)
- **Base Flattening**: Optional flat base for easy printing
- **Size Normalization**: Automatic scaling to target size (default: 80mm)

#### Quality Enhancement
- **4 Optimization Levels**:
  - Original: 40k faces, 1.9 MB
  - Light: 160k faces, 7.6 MB (+1 subdivision)
  - Medium: 640k faces, 30.6 MB (+2 subdivisions, recommended)
  - Heavy: 2.5M faces, 122 MB (+3 subdivisions)
- **Laplacian Smoothing**: Noise reduction while preserving features
- **Topology Cleanup**: Remove degenerate and duplicate faces

#### User Interface
- **Web Dashboard**: Modern, responsive interface
- **Real-time Progress**: Live updates during generation
- **3D Preview**: Interactive model viewer (model-viewer)
- **Download Options**: STL, 3MF, GLB formats
- **Task Management**: View and manage generation history

#### Developer Tools
- **REST API**: Full-featured API for integration
- **CLI Tools**: Command-line utilities for batch processing
- **Extensible Pipeline**: Easy to add new models and processors
- **Comprehensive Logging**: Detailed logs for debugging

### Technical Details

#### System Requirements
- **GPU**: NVIDIA RTX 3060 (8GB) or better
- **RAM**: 16GB minimum, 32GB recommended
- **Storage**: 20GB for models and outputs
- **OS**: Windows 10/11 or Linux
- **Python**: 3.12+
- **CUDA**: 12.8

#### Performance Benchmarks
- **Single Image**: 8-10 minutes (RTX 5060 8GB)
- **Multi-view**: 10-13 minutes (RTX 5060 8GB)
- **Peak VRAM**: ~6.0GB with mmgp
- **Output Quality**: 80-90% professional level

#### Known Limitations
- Detail quality moderate compared to professional models (40k base faces)
- Requires good quality input photos (well-lit, clear subject)
- Limited to objects that fit in a single view or 4 orthogonal views
- No texture generation (geometry only)
- Single object per generation (no multi-object scenes)

### Fixed
- **Post-processing Bug**: Fixed `keep_largest_component` selecting wrong part by area instead of face count
- **50-step Generation**: Fixed models becoming flat due to incorrect axis rotation
- **Second Generation Bug**: Fixed inference artifacts by clearing CUDA cache before each generation
- **Memory Leaks**: Fixed gradual VRAM increase across multiple generations

### Changed
- Upgraded to Hunyuan3D-2.1 (from 2.0)
- Switched from pure accelerate to mmgp for better memory management
- Improved axis detection for varied model orientations
- Enhanced error handling and recovery

### Removed
- Dependency on external reference models for optimization
- Hard-coded Y-up assumption in post-processing

## [0.9.0] - 2026-08-27

### Added
- Initial prototype
- Basic single-image generation
- Simple web interface
- Manual post-processing

### Known Issues
- Second generation produces flat models
- High VRAM usage (7.5GB)
- Limited post-processing options

---

## Release Notes

### Version 1.0.0 Highlights

This is the first stable release of Photo2Print. Key achievements:

✅ **Production Ready**: Stable, tested, and documented
✅ **8GB GPU Support**: Runs on consumer hardware
✅ **Quality Output**: Print-ready models in minutes
✅ **Easy to Use**: Web interface and clear documentation
✅ **Extensible**: Clean architecture for future enhancements

### Upgrade Notes

If upgrading from 0.9.0:

1. Reinstall dependencies: `pip install -r requirements.txt`
2. Clear old model cache: `rm -rf models/`
3. Update configuration if customized
4. Review new post-processing options

### Migration Guide

**From 0.9.0 to 1.0.0**:

**API Changes**:
- `generate()` now returns task_id instead of direct path
- Use `/api/status/{task_id}` to check progress
- Download from `/outputs/{task_id}/model.stl`

**Configuration**:
```python
# Old (0.9.0)
num_steps = 30

# New (1.0.0)
num_steps = 50  # Better quality
```

**Post-processing**:
- Axis rotation is now automatic
- No need to manually fix orientation
- Water-tight repair is automatic

---

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for how to contribute to this changelog.

## Links

- [Repository](https://github.com/yourusername/photo2print)
- [Documentation](https://github.com/yourusername/photo2print/tree/main/docs)
- [Issues](https://github.com/yourusername/photo2print/issues)
- [Releases](https://github.com/yourusername/photo2print/releases)
