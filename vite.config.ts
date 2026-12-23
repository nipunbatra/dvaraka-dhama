import {defineConfig} from 'vite';
export default defineConfig({base:'./',build:{target:'es2022',chunkSizeWarningLimit:2500},server:{hmr:false,port:5188,strictPort:true,host:'127.0.0.1'}});
