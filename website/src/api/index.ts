import type { Benchmark, BenchmarkResponse, Demo, Platform, Resource } from '../types'

const fallbackPlatforms: Platform[] = [
  { id: 1, name: 'Genio Pro 5100 SOM', soc: 'MT8894', cpu: '1x Cortex-X925 3.1GHz + 3x Cortex-X4 2.8GHz + 4x Cortex-A720 2.3GHz', gpu: 'Immortalis-G925 MC11 · 3.1 TFLOPS', npu_tops: 53.0, memory: 'Up to 30 GB LPDDR5X-8533', interfaces: '2x 2.5GbE TSN, PCIe 4.0, USB 3.2, Wi-Fi 6E', description: 'Flagship Genio Pro SOM for edge GenAI, robotics and multi-camera vision, built on TSMC 3nm.', highlight: '53 TOPS · 7B LLM at 23 tokens/s', tier: 'Pro', process_node: 'TSMC 3nm', ai_detail: '8th-gen NPU (4x MDLA5.5 + 2x MVPU), 53 TOPS; 7B LLM at 23 tokens/s with VLM support', camera: 'Up to 16 camera inputs · 3x ISP · triple 36MP@30fps', display: 'Up to 3x 4K60 · MIPI-DSI, eDP 1.5, DP 1.4 MST', longevity: 'Available until 2036', applications: 'AMR, drones, machine vision, edge AI systems, logistics', source_url: 'https://genio.mediatek.com/genio-pro-5100' },
  { id: 2, name: 'Genio 720 SOM', soc: 'MT8391', cpu: '2x Cortex-A78 2.4GHz + 6x Cortex-A55 2.0GHz', gpu: 'Mali-G57 MC2 @ 1.1GHz', npu_tops: 9.0, memory: 'Up to 16 GB LPDDR5 / LPDDR5X', interfaces: 'GbE TSN, PCIe 2.0, USB 3.2, Wi-Fi 6E (7-ready)', description: 'Power-efficient 6nm mainstream SOM with edge GenAI, dual displays and enterprise Android support.', highlight: '10 TOPS system AI · 6nm', tier: 'Mainstream', process_node: 'TSMC 6nm', ai_detail: '8th-gen NPU: 9 TOPS NPU / 10 TOPS system; YOLOX + ByteTrack + Qwen3 VLM on one chip', camera: '2x MIPI-CSI 4L · 6x FHD30 virtual channels · 2x ISP', display: 'Dual 2.5K60 or single 4K60 / UW5K60', longevity: 'Available until 2035', applications: 'Video surveillance, smart retail, HMI, enterprise Android', source_url: 'https://genio.mediatek.com/genio-720' },
  { id: 3, name: 'Genio 510 SOM', soc: 'MT8365', cpu: '2x Cortex-A75 @ 2.0 GHz + 6x Cortex-A55', gpu: 'Mali-G52 MC3', npu_tops: 2.0, memory: 'Up to 8 GB LPDDR4X', interfaces: 'MIPI CSI-2 x4, GbE, USB 3.0, Wi-Fi 5, BT 5.0', description: 'Entry-level edge AI module for cost-sensitive vision and HMI devices.', highlight: 'Efficient 2 TOPS inference', tier: 'Value', process_node: '12nm', ai_detail: 'MediaTek NPU for INT8 vision inference on TFLite', camera: 'Up to 4 camera inputs · ISP with AI-FD', display: 'Single FHD60 · MIPI-DSI / HDMI', longevity: 'Long-life industrial supply', applications: 'HMI, smart vending, entry-level vision', source_url: 'https://genio.mediatek.com/' },
  { id: 4, name: 'Genio 700 SOM', soc: 'MT8390', cpu: '2x Cortex-A78 @ 2.4 GHz + 6x Cortex-A55', gpu: 'Mali-G610 MC3', npu_tops: 4.0, memory: 'Up to 8 GB LPDDR5', interfaces: 'MIPI CSI-2 x4, 2.5 GbE, USB 3.2, Wi-Fi 6, BT 5.2', description: 'Balanced performance and power for multi-camera industrial AI.', highlight: '4 TOPS with LPDDR5', tier: 'Mainstream', process_node: '6nm', ai_detail: 'MediaTek NPU with 4 TOPS for multi-stream vision analytics', camera: 'Up to 4 camera inputs · hardware ISP', display: 'Dual FHD60 / single 4K60', longevity: 'Long-life industrial supply', applications: 'Industrial vision, gateways, retail analytics', source_url: 'https://genio.mediatek.com/' },
  { id: 5, name: 'Genio 1200 SOM', soc: 'MT8395', cpu: '4x Cortex-A78 @ 2.6 GHz + 4x Cortex-A55', gpu: 'Mali-G78 MP6', npu_tops: 5.5, memory: 'Up to 16 GB LPDDR5', interfaces: 'MIPI CSI-2 x6, 2.5 GbE, USB 3.2, PCIe 2.0, Wi-Fi 6E', description: 'Premium module for high-throughput vision, robotics and edge servers.', highlight: '5.5 TOPS flagship NPU', tier: 'Premium', process_node: '5nm', ai_detail: 'MediaTek NPU with 5.5 TOPS for high-throughput inference', camera: 'Up to 6 camera inputs · hardware ISP', display: 'Up to 2x 4K60', longevity: 'Long-life industrial supply', applications: 'Robotics, edge servers, multi-camera analytics', source_url: 'https://genio.mediatek.com/' },
]

const modelNames = ['YOLOv8n', 'YOLOv8s', 'ResNet-50', 'MobileNetV3-S', 'DeepLabV3+']
const taskByModel = ['Object Detection', 'Object Detection', 'Classification', 'Classification', 'Segmentation']
const matrix = [
  [[180.0, 4.8, 118], [82.0, 6.2, 186], [420.0, 4.2, 92], [880.0, 3.8, 48], [52.0, 7.5, 264]],
  [[68.0, 4.1, 118], [28.5, 4.8, 186], [150.0, 3.6, 92], [330.0, 3.2, 48], [20.0, 5.4, 264]],
  [[15.8, 3.1, 118], [6.7, 3.6, 186], [35.2, 2.9, 92], [78.0, 2.6, 48], [4.6, 4.2, 264]],
  [[31.0, 4.6, 118], [13.2, 5.2, 186], [69.5, 4.3, 92], [152.0, 3.9, 48], [9.0, 6.1, 264]],
  [[42.5, 6.8, 118], [18.3, 7.5, 186], [95.0, 6.4, 92], [210.0, 5.8, 48], [12.4, 8.7, 264]],
]

const fallbackBenchmarks: Benchmark[] = fallbackPlatforms.flatMap((platform, pIndex) =>
  modelNames.map((model, mIndex) => {
    const [fps, power, memory] = matrix[pIndex][mIndex]
    return {
      id: pIndex * 10 + mIndex + 1,
      platform_id: platform.id,
      platform_name: platform.name,
      model_id: mIndex + 1,
      model_name: model,
      task: taskByModel[mIndex],
      fps,
      latency_ms: Math.round((1000 / fps) * 10) / 10,
      power_w: power,
      memory_mb: memory,
      sample: true,
      tested_at: '2026-11-25',
    }
  }),
)

const fallbackDemos: Demo[] = [
  { id: 1, title: 'Edge GenAI Assistant', task: 'GenAI', description: 'Runs a quantized 7B-parameter language model entirely on the 8th-gen NPU, with vision-language support on the same SoC.', platform_name: 'Genio Pro 5100 SOM', model_name: '7B LLM', metric: '23 tokens/s · VLM ready', palette: 'from-lime-200 to-emerald-400' },
  { id: 2, title: '16-Stream Video Analytics', task: 'Video Analytics', description: 'Combines YOLOX detection, ByteTrack and a Qwen3 VLM in a fanless surveillance box handling up to 16 camera streams.', platform_name: 'Genio 720 SOM', model_name: 'YOLOX + ByteTrack', metric: '16 streams · fanless', palette: 'from-emerald-100 to-teal-300' },
  { id: 3, title: 'Real-time Object Detection', task: 'Object Detection', description: 'Detects people, vehicles and industrial parts in a live camera stream with sub-30 ms latency.', platform_name: 'Genio 1200 SOM', model_name: 'YOLOv8n', metric: '42.5 FPS / 23.5 ms', palette: 'from-lime-200 to-emerald-400' },
  { id: 4, title: 'Industrial Defect Inspection', task: 'Object Detection', description: 'Flags surface anomalies on a production line using a quantized YOLOv8s model.', platform_name: 'Genio 700 SOM', model_name: 'YOLOv8s', metric: '13.2 FPS / 75.8 ms', palette: 'from-emerald-100 to-teal-300' },
  { id: 5, title: 'Scene Classification', task: 'Classification', description: 'Classifies 1,000 ImageNet categories at high throughput for smart retail analytics.', platform_name: 'Genio 1200 SOM', model_name: 'ResNet-50', metric: '95.0 FPS / 10.5 ms', palette: 'from-green-100 to-lime-300' },
  { id: 6, title: 'Semantic Segmentation', task: 'Segmentation', description: 'Pixel-level scene parsing for autonomous navigation and robotic vision systems.', platform_name: 'Genio 1200 SOM', model_name: 'DeepLabV3+', metric: '12.4 FPS / 80.6 ms', palette: 'from-teal-100 to-green-300' },
]

const fallbackResources: Resource[] = [
  { id: 1, title: 'Genio Pro 5100 SOM Datasheet', category: 'Docs', version: 'v1.0', description: 'MT8894 pinout, 3nm power envelope, camera/display interfaces and industrial temperature ratings.', file_size: '8.4 MB', updated_at: '2026-11-28', url: 'https://genio.mediatek.com/genio-pro-5100' },
  { id: 2, title: 'Genio 720 SOM EVK Guide', category: 'Docs', version: 'v1.1', description: 'Bring-up guide for the MT8391 evaluation kit, including camera, display and NPU quickstart.', file_size: '5.7 MB', updated_at: '2026-11-22', url: 'https://genio.mediatek.com/genio-720' },
  { id: 3, title: 'Genio SOM BSP', category: 'BSP', version: 'v1.2.0', description: 'Yocto-based board support package with camera, display and NPU drivers.', file_size: '1.8 GB', updated_at: '2026-11-18', url: 'https://example.com/mobiwire/bsp/genio-bsp-v1.2.0.tar.gz' },
  { id: 4, title: 'NeuroPilot AI SDK', category: 'SDK', version: 'v5.0.2', description: 'Model deployment toolkit for MTK Genio NPU with quantization and profiling.', file_size: '620 MB', updated_at: '2026-10-30', url: 'https://example.com/mobiwire/sdk/neuropilot-v5.0.2.zip' },
  { id: 5, title: 'Model Conversion Guide', category: 'Docs', version: 'v2.1', description: 'Step-by-step instructions to convert ONNX and TensorFlow models to TFLite.', file_size: '4.2 MB', updated_at: '2026-11-02', url: 'https://example.com/mobiwire/docs/model-conversion-v2.1.pdf' },
  { id: 6, title: 'Genio 1200 SOM Datasheet', category: 'Docs', version: 'v1.1', description: 'Electrical specifications, pinout and mechanical dimensions of the flagship SOM.', file_size: '6.5 MB', updated_at: '2026-09-14', url: 'https://example.com/mobiwire/docs/genio-1200-datasheet-v1.1.pdf' },
  { id: 7, title: 'Quick Start Guide', category: 'Docs', version: 'v1.0', description: 'Unboxing, flashing and first AI demo in under 15 minutes.', file_size: '2.1 MB', updated_at: '2026-08-25', url: 'https://example.com/mobiwire/docs/quick-start-v1.0.pdf' },
  { id: 8, title: 'Demo Source Code', category: 'SDK', version: 'v1.0.1', description: 'Reference applications for detection, classification and segmentation demos.', file_size: '12 MB', updated_at: '2026-11-20', url: 'https://example.com/mobiwire/sdk/demo-sources-v1.0.1.zip' },
]

function getJSON<T>(path: string, fallback: T): Promise<T> {
  return fetch(path)
    .then((response) => {
      if (!response.ok) {
        return Promise.reject(new Error(`API returned ${response.status}`)) as Promise<T>
      }
      return response.json() as Promise<T>
    })
    .catch((error) => {
      console.error(`[api] ${path} unavailable, using bundled sample data`, error)
      return fallback
    })
}

export function fetchPlatforms(): Promise<Platform[]> {
  return getJSON<Platform[]>('/api/platforms', fallbackPlatforms)
}

export function fetchBenchmarks(params: { platform_id?: number; task?: string; model_id?: number } = {}): Promise<BenchmarkResponse> {
  const query = new URLSearchParams()
  if (params.platform_id) query.set('platform_id', String(params.platform_id))
  if (params.task) query.set('task', params.task)
  if (params.model_id) query.set('model_id', String(params.model_id))
  const suffix = query.toString() ? `?${query.toString()}` : ''

  const fallback: BenchmarkResponse = {
    platforms: fallbackPlatforms.map((item) => item.name),
    tasks: [...new Set(taskByModel)],
    models: modelNames,
    sample: true,
    total: fallbackBenchmarks.length,
    items: fallbackBenchmarks,
  }
  return getJSON<BenchmarkResponse>(`/api/benchmarks${suffix}`, fallback)
}

export function fetchDemos(): Promise<Demo[]> {
  return getJSON<Demo[]>('/api/demos', fallbackDemos)
}

export function fetchResources(): Promise<Resource[]> {
  return getJSON<Resource[]>('/api/resources', fallbackResources)
}
