import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Dashboard from './pages/Dashboard';
import PromptDetail from './pages/PromptDetail';
import './App.css';

function App() {
    return (
        <Router>
            <Routes>
                <Route path="/" element={<Dashboard />} />
                <Route path="/prompts/:id" element={<PromptDetail />} />
            </Routes>
        </Router>
    );
}

export default App;
