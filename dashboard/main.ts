import data from '../Data/Outputs/Layers/Dashboard/data.json';
import { historyMarkup, storyProfile } from './charts';
import { setupStory } from './story';

const trendSVG =
  '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="185" viewBox="0 0 600 185" font-family="Segoe UI, sans-serif" font-size="12" fill="#d6dce4"><rect width="600" height="185" fill="#18181c"/>' +
  historyMarkup(0, 600, 185, data.rows.length - 1, data.rows) +
  '</svg>';

const loading = document.getElementById('analysisLoading')!;
const loadError = document.getElementById('analysisError')!;
let analysis: typeof import('./app') | undefined;

setupStory(
  storyProfile(),
  'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(trendSVG),
  async (reading, explore) => {
    if (reading) {
      loading.hidden = true;
      document.body.classList.remove('loadingAnalysis');
      analysis?.setAnalysisVisible(false, false);
      return;
    }
    if (!analysis) {
      document.body.classList.add('loadingAnalysis');
      loading.hidden = false;
      loadError.hidden = true;
      loading.classList.remove('failed');
      try {
        analysis = await import('./app');
      } catch {
        loading.classList.add('failed');
        loadError.hidden = false;
        return;
      }
      if (document.body.classList.contains('reading')) return;
      loading.hidden = true;
      document.body.classList.remove('loadingAnalysis');
    }
    analysis.setAnalysisVisible(true, explore);
  },
);
