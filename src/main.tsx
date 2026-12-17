import '@astryxdesign/core/reset.css';
import '@astryxdesign/core/astryx.css';
import 'katex/dist/katex.min.css';
import './styles/content.css';

import {StrictMode} from 'react';
import {createRoot} from 'react-dom/client';
import {BrowserRouter} from 'react-router-dom';
import {App} from './App';

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
);
