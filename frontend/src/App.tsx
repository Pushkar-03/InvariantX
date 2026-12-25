import React from "react";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";
import { AppLayout } from "./layouts/AppLayout";
import { DashboardPage } from "./pages/DashboardPage";
import { NewReviewPage } from "./pages/NewReviewPage";
import { ReviewResultsPage } from "./pages/ReviewResultsPage";
import { ReviewHistoryPage } from "./pages/ReviewHistoryPage";

export const App: React.FC = () => {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<AppLayout />}>
          <Route path="/" element={<DashboardPage />} />
          <Route path="/review/new" element={<NewReviewPage />} />
          <Route path="/reviews/:reviewId" element={<ReviewResultsPage />} />
          <Route path="/history" element={<ReviewHistoryPage />} />
          <Route path="*" element={<Navigate to="/" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
};

export default App;
