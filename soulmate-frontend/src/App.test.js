import { render, screen } from "@testing-library/react";
import App from "./App";

beforeEach(() => localStorage.clear());

test("shows the auth screen when logged out", () => {
  render(<App />);
  expect(screen.getByText(/Dating & Matrimony/i)).toBeInTheDocument();
});
