import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import path from 'path'

// https://vite.dev/config/
export default defineConfig({
  plugins: [vue()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src')
    }
  },
  optimizeDeps: {
    include: ['html2pdf.js'],
    esbuildOptions: {
      loader: {
        '.js': 'jsx'
      }
    }
  },
  ssr: {
    noExternal: ['html2pdf.js']
  },
  build: {
    outDir: 'dist',  // 먼저 dist에 빌드
    emptyOutDir: true,
    assetsDir: 'assets',
    chunkSizeWarningLimit: 1000, // 청크 크기 경고 임계값 증가 (500KB → 1000KB)
    rollupOptions: {
      output: {
        // 해시를 포함한 파일명으로 빌드 (캐싱 최적화)
        entryFileNames: 'assets/[name]-[hash].js',
        chunkFileNames: 'assets/[name]-[hash].js',
        assetFileNames: 'assets/[name]-[hash].[ext]',
        // 코드 스플리팅: 큰 라이브러리들을 별도 청크로 분리
        manualChunks: {
          // Vue 관련 라이브러리
          'vue-vendor': ['vue', 'vue-router'],
          // 차트 라이브러리 (CRM 페이지에서만 사용)
          'chart-vendor': ['chart.js', 'vue-chartjs'],
          // PDF 생성 라이브러리 (결과 페이지에서만 사용)
          'pdf-vendor': ['html2pdf.js'],
          // HTTP 클라이언트
          'axios-vendor': ['axios']
        }
      }
    }
  },
  server: {
    // Vite는 기본적으로 모든 경로를 index.html로 fallback
    // Vue Router history mode를 위한 설정
    fs: {
      // 프로젝트 루트를 허용
      allow: ['..']
    },
    // 명시적으로 모든 경로를 index.html로 fallback하도록 설정
    // Vite는 기본적으로 SPA를 지원하지만, 명시적으로 설정
    proxy: {
      '/api': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        secure: false,
        ws: true, // WebSocket 지원
        configure: (proxy, _options) => {
          proxy.on('error', (err, _req, res) => {
            console.log('프록시 오류:', err);
          });
          proxy.on('proxyReq', (proxyReq, req, _res) => {
            console.log('프록시 요청:', req.method, req.url);
          });
        }
      },
      '/chat': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        secure: false
      },
      '/cancer-info': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        secure: false
      },
      '/additional-consultation': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        secure: false
      },
      // 이니시스 결제 콜백: POST 요청은 Flask로 프록시, GET 요청은 Vue Router가 처리
      '/payment/callback': {
        target: 'http://localhost:5000',
        changeOrigin: true,
        secure: false,
        // GET 요청은 Vue Router가 처리하도록 프록시 우회
        bypass: (req, res, options) => {
          if (req.method === 'GET') {
            // GET 요청은 index.html로 fallback하여 Vue Router가 처리
            console.log('📥 GET 요청은 Vue Router가 처리:', req.url);
            return '/index.html';
          }
          // POST 요청은 Flask로 프록시
          console.log('📤 POST 요청을 Flask로 프록시:', req.url);
          return null;
        }
      }
    }
  }
})

