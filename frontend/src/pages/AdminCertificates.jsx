import { useState, useEffect } from "react";
import { useNavigate, Link, useLocation } from "react-router-dom";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { 
  GraduationCap, 
  LayoutDashboard,
  BookOpen,
  Users,
  Award,
  LogOut,
  Menu,
  X,
  Search,
  RefreshCw,
  CheckCircle,
  Copy,
  Tag,
  Palette
} from "lucide-react";
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from "../components/ui/table";
import { toast } from "sonner";
import axios from "axios";
import { API } from "../App";

export default function AdminCertificates({ auth }) {
  const navigate = useNavigate();
  const location = useLocation();
  const [certificates, setCertificates] = useState([]);
  const [loading, setLoading] = useState(true);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [search, setSearch] = useState('');
  const [reissuing, setReissuing] = useState(null);

  useEffect(() => {
    fetchCertificates();
  }, []);

  const fetchCertificates = async () => {
    try {
      const token = localStorage.getItem("bt_token");
      const response = await axios.get(`${API}/admin/certificates`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      setCertificates(response.data);
    } catch (error) {
      toast.error("Failed to load certificates");
    }
    setLoading(false);
  };

  const handleReissue = async (certificateId) => {
    setReissuing(certificateId);
    try {
      const token = localStorage.getItem("bt_token");
      await axios.post(`${API}/admin/certificates/reissue/${certificateId}`, {}, {
        headers: { Authorization: `Bearer ${token}` }
      });
      toast.success("Certificate reissued with new number");
      fetchCertificates();
    } catch (error) {
      toast.error("Failed to reissue certificate");
    }
    setReissuing(null);
  };

  const copyToClipboard = (text) => {
    navigator.clipboard.writeText(text);
    toast.success("Copied to clipboard");
  };

  const handleLogout = async () => {
    await auth.logout();
    navigate('/');
  };

  const navItems = [
    { icon: LayoutDashboard, label: 'Dashboard', path: '/admin/dashboard' },
    { icon: BookOpen, label: 'Courses', path: '/admin/courses' },
    { icon: Tag, label: 'Coupons', path: '/admin/coupons' },
    { icon: Users, label: 'Students', path: '/admin/students' },
    { icon: Award, label: 'Certificates', path: '/admin/certificates' },
  ];

  const filteredCertificates = certificates.filter(cert => 
    cert.certificate_number?.toLowerCase().includes(search.toLowerCase()) ||
    cert.user_name?.toLowerCase().includes(search.toLowerCase()) ||
    cert.course_title?.toLowerCase().includes(search.toLowerCase())
  );

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#F8FAFC]">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-[#0F52BA]"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#F8FAFC]" data-testid="admin-certificates">
      {/* Mobile Header */}
      <div className="lg:hidden bg-white border-b border-[#E2E8F0] px-4 py-3 flex items-center justify-between sticky top-0 z-50">
        <Link to="/admin/dashboard" className="flex items-center space-x-2">
          <GraduationCap className="h-8 w-8 text-[#0F52BA]" />
          <span className="text-xl font-bold text-[#0F172A]" style={{ fontFamily: 'Outfit' }}>Admin</span>
        </Link>
        <button onClick={() => setSidebarOpen(!sidebarOpen)}>
          {sidebarOpen ? <X className="h-6 w-6" /> : <Menu className="h-6 w-6" />}
        </button>
      </div>

      <div className="flex">
        {/* Sidebar */}
        <aside className={`fixed lg:sticky top-0 left-0 h-screen w-64 bg-white border-r border-[#E2E8F0] z-40 transform transition-transform duration-300 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'
        }`}>
          <div className="p-6 border-b border-[#E2E8F0] hidden lg:block">
            <Link to="/admin/dashboard" className="flex items-center space-x-2">
              <GraduationCap className="h-8 w-8 text-[#0F52BA]" />
              <span className="text-xl font-bold text-[#0F172A]" style={{ fontFamily: 'Outfit' }}>
                BT Academy
              </span>
            </Link>
          </div>

          <nav className="p-4">
            <p className="text-xs text-[#64748B] font-medium uppercase tracking-wider mb-4 px-3">Menu</p>
            {navItems.map((item) => (
              <Link
                key={item.path}
                to={item.path}
                className={`flex items-center space-x-3 px-3 py-2.5 rounded-lg mb-1 transition-colors ${
                  location.pathname === item.path
                    ? 'bg-[#E0F2FE] text-[#0F52BA]'
                    : 'text-[#64748B] hover:bg-[#F1F5F9] hover:text-[#0F172A]'
                }`}
                onClick={() => setSidebarOpen(false)}
              >
                <item.icon className="h-5 w-5" />
                <span className="font-medium">{item.label}</span>
              </Link>
            ))}
          </nav>

          <div className="absolute bottom-0 left-0 right-0 p-4 border-t border-[#E2E8F0]">
            <Button 
              variant="ghost" 
              className="w-full justify-start text-red-600 hover:text-red-700 hover:bg-red-50"
              onClick={handleLogout}
            >
              <LogOut className="h-5 w-5 mr-3" />
              Logout
            </Button>
          </div>
        </aside>

        {/* Main Content */}
        <main className="flex-1 p-6 lg:p-8 min-h-screen">
          {/* Header */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between mb-8 gap-4">
            <div>
              <h1 className="text-2xl font-bold text-[#0F172A]" style={{ fontFamily: 'Outfit' }}>
                Certificates
              </h1>
              <p className="text-[#64748B]">{certificates.length} certificates issued</p>
            </div>
            <Link to="/admin/certificate-designer">
              <Button className="bg-[#0F52BA] hover:bg-[#0F52BA]/90 text-white" data-testid="certificate-designer-btn">
                <Palette className="h-4 w-4 mr-2" /> Customize Template
              </Button>
            </Link>
          </div>

          {/* Search */}
          <div className="bg-white rounded-xl p-4 border border-[#E2E8F0] mb-6">
            <div className="relative">
              <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-[#64748B]" />
              <Input
                placeholder="Search by certificate number, student, or course..."
                className="pl-10"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                data-testid="search-certificates-input"
              />
            </div>
          </div>

          {/* Certificates Table */}
          <div className="bg-white rounded-xl border border-[#E2E8F0] overflow-hidden">
            <Table>
              <TableHeader>
                <TableRow>
                  <TableHead>Certificate Number</TableHead>
                  <TableHead>Student</TableHead>
                  <TableHead className="hidden md:table-cell">Course</TableHead>
                  <TableHead className="hidden lg:table-cell">Issued Date</TableHead>
                  <TableHead className="text-right">Actions</TableHead>
                </TableRow>
              </TableHeader>
              <TableBody>
                {filteredCertificates.map((cert) => (
                  <TableRow key={cert.certificate_id}>
                    <TableCell>
                      <div className="flex items-center space-x-2">
                        <code className="px-2 py-1 bg-[#F1F5F9] rounded text-[#0F52BA] text-sm">
                          {cert.certificate_number}
                        </code>
                        <button 
                          onClick={() => copyToClipboard(cert.certificate_number)}
                          className="text-[#64748B] hover:text-[#0F172A]"
                        >
                          <Copy className="h-4 w-4" />
                        </button>
                      </div>
                    </TableCell>
                    <TableCell>
                      <div>
                        <p className="font-medium text-[#0F172A]">{cert.user_name}</p>
                        <p className="text-xs text-[#64748B]">{cert.user_email}</p>
                      </div>
                    </TableCell>
                    <TableCell className="hidden md:table-cell">
                      <p className="text-[#0F172A] truncate max-w-[200px]">{cert.course_title}</p>
                    </TableCell>
                    <TableCell className="hidden lg:table-cell text-[#64748B]">
                      {new Date(cert.issued_at).toLocaleDateString()}
                    </TableCell>
                    <TableCell className="text-right">
                      <div className="flex justify-end space-x-2">
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => window.open(`/verify/${cert.certificate_number}`, '_blank')}
                          className="text-[#0F52BA]"
                        >
                          <CheckCircle className="h-4 w-4 mr-1" /> Verify
                        </Button>
                        <Button
                          variant="ghost"
                          size="sm"
                          onClick={() => handleReissue(cert.certificate_id)}
                          disabled={reissuing === cert.certificate_id}
                          className="text-[#F59E0B]"
                          data-testid={`reissue-${cert.certificate_id}`}
                        >
                          <RefreshCw className={`h-4 w-4 mr-1 ${reissuing === cert.certificate_id ? 'animate-spin' : ''}`} />
                          Reissue
                        </Button>
                      </div>
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>

            {filteredCertificates.length === 0 && (
              <div className="p-12 text-center text-[#64748B]">
                <Award className="h-12 w-12 mx-auto mb-4 text-[#CBD5E1]" />
                <p>No certificates found</p>
              </div>
            )}
          </div>
        </main>
      </div>

      {/* Mobile Overlay */}
      {sidebarOpen && (
        <div 
          className="fixed inset-0 bg-black/50 z-30 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}
    </div>
  );
}
