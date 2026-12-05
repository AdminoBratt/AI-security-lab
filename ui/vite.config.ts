import react from '@vitejs/plugin-react';
import {defineConfig} from 'vite';

// Relative paths so the built page opens from any folder.
export default defineConfig({plugins: [react()], base: './'});
