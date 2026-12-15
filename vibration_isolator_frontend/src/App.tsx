// vibration_isolator: маршруты приложения. Общая оболочка VibrationIsolatorLayout оборачивает все страницы.
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { VibrationIsolatorLayout } from "./VibrationIsolatorLayout";
import { VibrationIsolatorListPage } from "./pages/VibrationIsolatorListPage";
import { VibrationIsolatorFeedPage } from "./pages/VibrationIsolatorFeedPage";
import { VibrationIsolatorDetailPage } from "./pages/VibrationIsolatorDetailPage";
import { VIBRATION_ISOLATOR_ROUTES } from "./vibrationIsolatorRoutes";

function App() {
  return (
    <BrowserRouter future={{ v7_startTransition: true, v7_relativeSplatPath: true }}>
      <Routes>
        <Route element={<VibrationIsolatorLayout />}>
          <Route path={VIBRATION_ISOLATOR_ROUTES.LIST} element={<VibrationIsolatorListPage />} />
          <Route path={VIBRATION_ISOLATOR_ROUTES.FEED} element={<VibrationIsolatorFeedPage />} />
          <Route path={`${VIBRATION_ISOLATOR_ROUTES.DETAIL}/:id`} element={<VibrationIsolatorDetailPage />} />
          <Route path="*" element={<Navigate to={VIBRATION_ISOLATOR_ROUTES.LIST} replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
