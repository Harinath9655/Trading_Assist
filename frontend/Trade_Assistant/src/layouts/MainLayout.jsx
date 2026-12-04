
import Sidebar from "../components/Sidebar";
import Navbar from "../components/Navbar";

const MainLayout = ({ children }) => {
  return (
    <div
      className="flex min-h-screen w-full transition-colors"
      style={{
        backgroundColor: "var(--page-bg)",
        color: "var(--text-color)",
      }}
    >
      <Sidebar />

      <div className="flex-1 min-w-0">
        <Navbar />

        <main
          className="min-h-[calc(100vh-80px)] transition-colors"
          style={{
            backgroundColor: "var(--page-bg)",
            color: "var(--text-color)",
          }}
        >
          {children}
        </main>
      </div>
    </div>
  );
};

export default MainLayout;
