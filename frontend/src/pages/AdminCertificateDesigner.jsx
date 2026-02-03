import { useState, useEffect, useRef } from "react";
import { useNavigate, Link, useLocation } from "react-router-dom";
import { Button } from "../components/ui/button";
import { Input } from "../components/ui/input";
import { Label } from "../components/ui/label";
import { 
  GraduationCap, 
  LayoutDashboard,
  BookOpen,
  Users,
  Award,
  LogOut,
  Menu,
  X,
  Tag,
  Save,
  Loader2,
  RotateCcw,
  Palette,
  Type,
  Image,
  FileSignature,
  Eye,
  Upload,
  Trash2
} from "lucide-react";
import {
  Select,
  SelectContent,
  SelectItem,
  SelectTrigger,
  SelectValue,
} from "../components/ui/select";
import { Switch } from "../components/ui/switch";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "../components/ui/tabs";
import { toast } from "sonner";
import axios from "axios";
import { API } from "../App";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;

// Image Upload Component
function ImageUploader({ label, value, onChange, accept = "image/*", maxSize = 5, description }) {
  const fileInputRef = useRef(null);
  const [uploading, setUploading] = useState(false);
  const [dragOver, setDragOver] = useState(false);

  const handleFileSelect = async (file) => {
    if (!file) return;
    
    // Validate file type
    if (!file.type.startsWith('image/')) {
      toast.error("Please select an image file");
      return;
    }
    
    // Validate file size
    if (file.size > maxSize * 1024 * 1024) {
      toast.error(`File too large. Maximum size is ${maxSize}MB`);
      return;
    }
    
    setUploading(true);
    
    try {
      const formData = new FormData();
      formData.append('file', file);
      
      const token = localStorage.getItem("bt_token");
      const response = await axios.post(`${API}/admin/upload-image`, formData, {
        headers: {
          Authorization: `Bearer ${token}`,
          'Content-Type': 'multipart/form-data'
        }
      });
      
      // Construct full URL for the uploaded image
      const imageUrl = `${BACKEND_URL}${response.data.url}`;
      onChange(imageUrl);
      toast.success("Image uploaded successfully");
    } catch (error) {
      console.error("Upload error:", error);
      toast.error(error.response?.data?.detail || "Failed to upload image");
    }
    
    setUploading(false);
  };

  const handleDrop = (e) => {
    e.preventDefault();
    setDragOver(false);
    const file = e.dataTransfer.files[0];
    handleFileSelect(file);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
    setDragOver(true);
  };

  const handleDragLeave = (e) => {
    e.preventDefault();
    setDragOver(false);
  };

  const handleRemove = () => {
    onChange("");
  };

  return (
    <div className="space-y-2">
      <Label>{label}</Label>
      {description && <p className="text-xs text-[#64748B]">{description}</p>}
      
      {value ? (
        <div className="relative group">
          <div className="border border-[#E2E8F0] rounded-lg p-3 bg-[#F8FAFC]">
            <img 
              src={value} 
              alt={label} 
              className="max-h-24 object-contain mx-auto"
            />
          </div>
          <div className="absolute top-2 right-2 flex gap-1 opacity-0 group-hover:opacity-100 transition-opacity">
            <Button
              type="button"
              variant="outline"
              size="sm"
              className="h-8 w-8 p-0 bg-white"
              onClick={() => fileInputRef.current?.click()}
            >
              <Upload className="h-4 w-4" />
            </Button>
            <Button
              type="button"
              variant="outline"
              size="sm"
              className="h-8 w-8 p-0 bg-white text-red-500 hover:text-red-600 hover:bg-red-50"
              onClick={handleRemove}
            >
              <Trash2 className="h-4 w-4" />
            </Button>
          </div>
        </div>
      ) : (
        <div
          className={`border-2 border-dashed rounded-lg p-6 text-center cursor-pointer transition-colors ${
            dragOver ? 'border-[#0F52BA] bg-[#E0F2FE]' : 'border-[#E2E8F0] hover:border-[#0F52BA] hover:bg-[#F8FAFC]'
          }`}
          onClick={() => fileInputRef.current?.click()}
          onDrop={handleDrop}
          onDragOver={handleDragOver}
          onDragLeave={handleDragLeave}
        >
          {uploading ? (
            <div className="flex flex-col items-center">
              <Loader2 className="h-8 w-8 text-[#0F52BA] animate-spin mb-2" />
              <p className="text-sm text-[#64748B]">Uploading...</p>
            </div>
          ) : (
            <div className="flex flex-col items-center">
              <Upload className="h-8 w-8 text-[#64748B] mb-2" />
              <p className="text-sm font-medium text-[#0F172A]">Click to upload or drag & drop</p>
              <p className="text-xs text-[#64748B] mt-1">PNG, JPG, WebP up to {maxSize}MB</p>
            </div>
          )}
        </div>
      )}
      
      <input
        ref={fileInputRef}
        type="file"
        accept={accept}
        className="hidden"
        onChange={(e) => handleFileSelect(e.target.files[0])}
      />
    </div>
  );
}

export default function AdminCertificateDesigner({ auth }) {
  const navigate = useNavigate();
  const location = useLocation();
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  
  const [template, setTemplate] = useState({
    academy_name: "BT Academy",
    logo_url: "",
    background_color: "#F8FAFC",
    background_image_url: "",
    primary_color: "#0F52BA",
    secondary_color: "#00A896",
    text_color: "#0F172A",
    accent_color: "#F59E0B",
    title_text: "Certificate of Completion",
    subtitle_text: "This is to certify that",
    description_text: "has successfully completed all the requirements and demonstrated proficiency in",
    signature_image_url: "",
    signature_name: "BT Academy",
    signature_title: "Director of Education",
    seal_image_url: "",
    show_seal: true,
    font_family: "Outfit",
    border_style: "solid",
    border_color: "#0F52BA"
  });

  // Sample certificate data for preview
  const sampleCertificate = {
    user_name: "John Doe",
    course_title: "Generative AI Fundamentals",
    certificate_number: "BT-2026-GA-123456",
    completion_date: new Date().toISOString()
  };

  useEffect(() => {
    fetchTemplate();
  }, []);

  const fetchTemplate = async () => {
    try {
      const response = await axios.get(`${API}/certificate-template`);
      setTemplate(prev => ({ ...prev, ...response.data }));
    } catch (error) {
      console.error("Failed to load template:", error);
    }
    setLoading(false);
  };

  const handleSave = async () => {
    setSaving(true);
    try {
      const token = localStorage.getItem("bt_token");
      await axios.put(`${API}/admin/certificate-template`, template, {
        headers: { Authorization: `Bearer ${token}` }
      });
      toast.success("Certificate template saved successfully");
    } catch (error) {
      toast.error("Failed to save template");
    }
    setSaving(false);
  };

  const handleReset = async () => {
    if (!window.confirm("Reset certificate template to default? This cannot be undone.")) return;
    
    try {
      const token = localStorage.getItem("bt_token");
      await axios.post(`${API}/admin/certificate-template/reset`, {}, {
        headers: { Authorization: `Bearer ${token}` }
      });
      toast.success("Template reset to default");
      fetchTemplate();
    } catch (error) {
      toast.error("Failed to reset template");
    }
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

  const fontOptions = [
    { value: "Outfit", label: "Outfit (Modern)" },
    { value: "Playfair Display", label: "Playfair Display (Elegant)" },
    { value: "Georgia", label: "Georgia (Classic)" },
    { value: "Times New Roman", label: "Times New Roman (Traditional)" },
    { value: "Arial", label: "Arial (Clean)" },
  ];

  const borderStyles = [
    { value: "solid", label: "Solid" },
    { value: "double", label: "Double" },
    { value: "dashed", label: "Dashed" },
    { value: "none", label: "None" },
  ];

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#F8FAFC]">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-[#0F52BA]"></div>
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-[#F8FAFC]" data-testid="admin-certificate-designer">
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
                  location.pathname === item.path || (item.path === '/admin/certificates' && location.pathname.includes('certificate'))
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
          <div className="flex flex-col sm:flex-row sm:items-center justify-between mb-6 gap-4">
            <div>
              <h1 className="text-2xl font-bold text-[#0F172A]" style={{ fontFamily: 'Outfit' }}>
                Certificate Designer
              </h1>
              <p className="text-[#64748B]">Customize how certificates look for your students</p>
            </div>
            <div className="flex space-x-3">
              <Button 
                variant="outline"
                onClick={handleReset}
                className="border-[#E2E8F0]"
              >
                <RotateCcw className="h-4 w-4 mr-2" /> Reset
              </Button>
              <Button 
                onClick={handleSave}
                className="bg-[#0F52BA] hover:bg-[#0F52BA]/90 text-white"
                disabled={saving}
                data-testid="save-template-btn"
              >
                {saving ? <Loader2 className="h-4 w-4 animate-spin mr-2" /> : <Save className="h-4 w-4 mr-2" />}
                Save Template
              </Button>
            </div>
          </div>

          <div className="grid lg:grid-cols-2 gap-6">
            {/* Settings Panel */}
            <div className="space-y-6">
              <Tabs defaultValue="branding" className="w-full">
                <TabsList className="grid w-full grid-cols-4 mb-4">
                  <TabsTrigger value="branding"><Palette className="h-4 w-4" /></TabsTrigger>
                  <TabsTrigger value="text"><Type className="h-4 w-4" /></TabsTrigger>
                  <TabsTrigger value="images"><Image className="h-4 w-4" /></TabsTrigger>
                  <TabsTrigger value="signature"><FileSignature className="h-4 w-4" /></TabsTrigger>
                </TabsList>

                {/* Branding Tab */}
                <TabsContent value="branding" className="space-y-4">
                  <div className="bg-white rounded-xl p-6 border border-[#E2E8F0]">
                    <h3 className="font-semibold text-[#0F172A] mb-4" style={{ fontFamily: 'Outfit' }}>
                      Colors & Style
                    </h3>
                    
                    <div className="grid grid-cols-2 gap-4">
                      <div className="space-y-2">
                        <Label>Primary Color</Label>
                        <div className="flex space-x-2">
                          <input 
                            type="color" 
                            value={template.primary_color}
                            onChange={(e) => setTemplate({...template, primary_color: e.target.value})}
                            className="w-10 h-10 rounded cursor-pointer"
                          />
                          <Input 
                            value={template.primary_color}
                            onChange={(e) => setTemplate({...template, primary_color: e.target.value})}
                            className="flex-1"
                          />
                        </div>
                      </div>
                      
                      <div className="space-y-2">
                        <Label>Secondary Color</Label>
                        <div className="flex space-x-2">
                          <input 
                            type="color" 
                            value={template.secondary_color}
                            onChange={(e) => setTemplate({...template, secondary_color: e.target.value})}
                            className="w-10 h-10 rounded cursor-pointer"
                          />
                          <Input 
                            value={template.secondary_color}
                            onChange={(e) => setTemplate({...template, secondary_color: e.target.value})}
                            className="flex-1"
                          />
                        </div>
                      </div>

                      <div className="space-y-2">
                        <Label>Text Color</Label>
                        <div className="flex space-x-2">
                          <input 
                            type="color" 
                            value={template.text_color}
                            onChange={(e) => setTemplate({...template, text_color: e.target.value})}
                            className="w-10 h-10 rounded cursor-pointer"
                          />
                          <Input 
                            value={template.text_color}
                            onChange={(e) => setTemplate({...template, text_color: e.target.value})}
                            className="flex-1"
                          />
                        </div>
                      </div>

                      <div className="space-y-2">
                        <Label>Accent Color (Seal)</Label>
                        <div className="flex space-x-2">
                          <input 
                            type="color" 
                            value={template.accent_color}
                            onChange={(e) => setTemplate({...template, accent_color: e.target.value})}
                            className="w-10 h-10 rounded cursor-pointer"
                          />
                          <Input 
                            value={template.accent_color}
                            onChange={(e) => setTemplate({...template, accent_color: e.target.value})}
                            className="flex-1"
                          />
                        </div>
                      </div>

                      <div className="space-y-2">
                        <Label>Background Color</Label>
                        <div className="flex space-x-2">
                          <input 
                            type="color" 
                            value={template.background_color}
                            onChange={(e) => setTemplate({...template, background_color: e.target.value})}
                            className="w-10 h-10 rounded cursor-pointer"
                          />
                          <Input 
                            value={template.background_color}
                            onChange={(e) => setTemplate({...template, background_color: e.target.value})}
                            className="flex-1"
                          />
                        </div>
                      </div>

                      <div className="space-y-2">
                        <Label>Border Color</Label>
                        <div className="flex space-x-2">
                          <input 
                            type="color" 
                            value={template.border_color}
                            onChange={(e) => setTemplate({...template, border_color: e.target.value})}
                            className="w-10 h-10 rounded cursor-pointer"
                          />
                          <Input 
                            value={template.border_color}
                            onChange={(e) => setTemplate({...template, border_color: e.target.value})}
                            className="flex-1"
                          />
                        </div>
                      </div>
                    </div>

                    <div className="grid grid-cols-2 gap-4 mt-4">
                      <div className="space-y-2">
                        <Label>Font Family</Label>
                        <Select value={template.font_family} onValueChange={(val) => setTemplate({...template, font_family: val})}>
                          <SelectTrigger>
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent>
                            {fontOptions.map(font => (
                              <SelectItem key={font.value} value={font.value}>{font.label}</SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>

                      <div className="space-y-2">
                        <Label>Border Style</Label>
                        <Select value={template.border_style} onValueChange={(val) => setTemplate({...template, border_style: val})}>
                          <SelectTrigger>
                            <SelectValue />
                          </SelectTrigger>
                          <SelectContent>
                            {borderStyles.map(style => (
                              <SelectItem key={style.value} value={style.value}>{style.label}</SelectItem>
                            ))}
                          </SelectContent>
                        </Select>
                      </div>
                    </div>
                  </div>
                </TabsContent>

                {/* Text Tab */}
                <TabsContent value="text" className="space-y-4">
                  <div className="bg-white rounded-xl p-6 border border-[#E2E8F0]">
                    <h3 className="font-semibold text-[#0F172A] mb-4" style={{ fontFamily: 'Outfit' }}>
                      Certificate Text
                    </h3>
                    
                    <div className="space-y-4">
                      <div className="space-y-2">
                        <Label>Academy Name</Label>
                        <Input 
                          value={template.academy_name}
                          onChange={(e) => setTemplate({...template, academy_name: e.target.value})}
                          placeholder="BT Academy"
                        />
                      </div>

                      <div className="space-y-2">
                        <Label>Title Text</Label>
                        <Input 
                          value={template.title_text}
                          onChange={(e) => setTemplate({...template, title_text: e.target.value})}
                          placeholder="Certificate of Completion"
                        />
                      </div>

                      <div className="space-y-2">
                        <Label>Subtitle Text</Label>
                        <Input 
                          value={template.subtitle_text}
                          onChange={(e) => setTemplate({...template, subtitle_text: e.target.value})}
                          placeholder="This is to certify that"
                        />
                      </div>

                      <div className="space-y-2">
                        <Label>Description Text</Label>
                        <Input 
                          value={template.description_text}
                          onChange={(e) => setTemplate({...template, description_text: e.target.value})}
                          placeholder="has successfully completed..."
                        />
                      </div>
                    </div>
                  </div>
                </TabsContent>

                {/* Images Tab */}
                <TabsContent value="images" className="space-y-4">
                  <div className="bg-white rounded-xl p-6 border border-[#E2E8F0]">
                    <h3 className="font-semibold text-[#0F172A] mb-4" style={{ fontFamily: 'Outfit' }}>
                      Images & Logo
                    </h3>
                    
                    <div className="space-y-4">
                      <div className="space-y-2">
                        <Label>Logo URL</Label>
                        <Input 
                          value={template.logo_url}
                          onChange={(e) => setTemplate({...template, logo_url: e.target.value})}
                          placeholder="https://example.com/logo.png"
                        />
                        {template.logo_url && (
                          <img src={template.logo_url} alt="Logo preview" className="h-16 mt-2 object-contain" />
                        )}
                      </div>

                      <div className="space-y-2">
                        <Label>Background Image URL (optional)</Label>
                        <Input 
                          value={template.background_image_url}
                          onChange={(e) => setTemplate({...template, background_image_url: e.target.value})}
                          placeholder="https://example.com/background.png"
                        />
                      </div>

                      <div className="space-y-2">
                        <Label>Seal Image URL (optional)</Label>
                        <Input 
                          value={template.seal_image_url}
                          onChange={(e) => setTemplate({...template, seal_image_url: e.target.value})}
                          placeholder="https://example.com/seal.png"
                        />
                      </div>

                      <div className="flex items-center justify-between">
                        <Label>Show Seal</Label>
                        <Switch
                          checked={template.show_seal}
                          onCheckedChange={(checked) => setTemplate({...template, show_seal: checked})}
                        />
                      </div>
                    </div>
                  </div>
                </TabsContent>

                {/* Signature Tab */}
                <TabsContent value="signature" className="space-y-4">
                  <div className="bg-white rounded-xl p-6 border border-[#E2E8F0]">
                    <h3 className="font-semibold text-[#0F172A] mb-4" style={{ fontFamily: 'Outfit' }}>
                      Signature Details
                    </h3>
                    
                    <div className="space-y-4">
                      <div className="space-y-2">
                        <Label>Signature Image URL (optional)</Label>
                        <Input 
                          value={template.signature_image_url}
                          onChange={(e) => setTemplate({...template, signature_image_url: e.target.value})}
                          placeholder="https://example.com/signature.png"
                        />
                        {template.signature_image_url && (
                          <img src={template.signature_image_url} alt="Signature preview" className="h-12 mt-2 object-contain" />
                        )}
                      </div>

                      <div className="space-y-2">
                        <Label>Signatory Name</Label>
                        <Input 
                          value={template.signature_name}
                          onChange={(e) => setTemplate({...template, signature_name: e.target.value})}
                          placeholder="John Smith"
                        />
                      </div>

                      <div className="space-y-2">
                        <Label>Signatory Title</Label>
                        <Input 
                          value={template.signature_title}
                          onChange={(e) => setTemplate({...template, signature_title: e.target.value})}
                          placeholder="Director of Education"
                        />
                      </div>
                    </div>
                  </div>
                </TabsContent>
              </Tabs>
            </div>

            {/* Live Preview */}
            <div className="space-y-4">
              <div className="flex items-center justify-between">
                <h3 className="font-semibold text-[#0F172A]" style={{ fontFamily: 'Outfit' }}>
                  <Eye className="h-5 w-5 inline mr-2" /> Live Preview
                </h3>
              </div>

              {/* Certificate Preview */}
              <div 
                className="rounded-2xl p-6 border-8 relative shadow-xl overflow-hidden"
                style={{
                  backgroundColor: template.background_color,
                  borderColor: template.border_color,
                  borderStyle: template.border_style,
                  fontFamily: template.font_family
                }}
              >
                {/* Background Image */}
                {template.background_image_url && (
                  <div 
                    className="absolute inset-0 opacity-10"
                    style={{
                      backgroundImage: `url(${template.background_image_url})`,
                      backgroundSize: 'cover',
                      backgroundPosition: 'center'
                    }}
                  />
                )}

                {/* Inner Border */}
                <div 
                  className="absolute inset-3 border-2 rounded-xl pointer-events-none"
                  style={{ borderColor: template.secondary_color }}
                />

                {/* Content */}
                <div className="relative z-10">
                  {/* Header */}
                  <div className="text-center mb-6">
                    <div className="flex items-center justify-center space-x-3 mb-4">
                      {template.logo_url ? (
                        <img src={template.logo_url} alt="Logo" className="h-12 object-contain" />
                      ) : (
                        <div 
                          className="w-12 h-12 rounded-xl flex items-center justify-center"
                          style={{ backgroundColor: template.primary_color }}
                        >
                          <GraduationCap className="h-7 w-7 text-white" />
                        </div>
                      )}
                      <span 
                        className="text-2xl font-bold"
                        style={{ color: template.text_color }}
                      >
                        {template.academy_name}
                      </span>
                    </div>
                    <h2 
                      className="text-3xl font-bold tracking-wider uppercase mb-2"
                      style={{ color: template.primary_color }}
                    >
                      {template.title_text}
                    </h2>
                    <p style={{ color: '#64748B' }}>{template.subtitle_text}</p>
                  </div>

                  {/* Content */}
                  <div className="text-center mb-6">
                    <p style={{ color: '#64748B' }} className="mb-3">This certificate is proudly presented to</p>
                    <h3 
                      className="text-4xl font-semibold mb-4 pb-3 border-b-4 inline-block"
                      style={{ 
                        color: template.text_color,
                        borderColor: template.secondary_color,
                        fontFamily: 'Playfair Display, serif'
                      }}
                    >
                      {sampleCertificate.user_name}
                    </h3>
                    <p style={{ color: '#475569' }} className="mb-3 max-w-md mx-auto">
                      {template.description_text}
                    </p>
                    <h4 
                      className="text-xl font-semibold"
                      style={{ color: template.primary_color }}
                    >
                      {sampleCertificate.course_title}
                    </h4>
                  </div>

                  {/* Footer */}
                  <div className="flex justify-between items-end mt-8">
                    <div className="text-center">
                      <div className="w-40 border-t-2 mb-2" style={{ borderColor: template.text_color }} />
                      <p className="text-xs uppercase tracking-wider" style={{ color: '#64748B' }}>Date of Completion</p>
                      <p className="text-sm font-medium" style={{ color: template.text_color }}>
                        {new Date(sampleCertificate.completion_date).toLocaleDateString('en-US', { 
                          year: 'numeric', month: 'long', day: 'numeric' 
                        })}
                      </p>
                    </div>

                    {/* Seal */}
                    {template.show_seal && (
                      <div 
                        className="w-16 h-16 rounded-full flex items-center justify-center shadow-lg"
                        style={{ 
                          background: `linear-gradient(135deg, ${template.accent_color} 0%, ${template.accent_color}dd 100%)`
                        }}
                      >
                        {template.seal_image_url ? (
                          <img src={template.seal_image_url} alt="Seal" className="w-10 h-10 object-contain" />
                        ) : (
                          <Award className="h-8 w-8 text-white" />
                        )}
                      </div>
                    )}

                    <div className="text-center">
                      {template.signature_image_url && (
                        <img src={template.signature_image_url} alt="Signature" className="h-8 mx-auto mb-1" />
                      )}
                      <div className="w-40 border-t-2 mb-2" style={{ borderColor: template.text_color }} />
                      <p className="text-sm font-medium" style={{ color: template.text_color }}>
                        {template.signature_name}
                      </p>
                      <p className="text-xs" style={{ color: '#64748B' }}>
                        {template.signature_title}
                      </p>
                    </div>
                  </div>

                  {/* Certificate Number */}
                  <div className="text-center mt-6">
                    <p 
                      className="text-xs font-mono px-3 py-1 rounded inline-block"
                      style={{ 
                        backgroundColor: '#F1F5F9',
                        color: template.primary_color 
                      }}
                    >
                      {sampleCertificate.certificate_number}
                    </p>
                  </div>
                </div>
              </div>

              <p className="text-sm text-[#64748B] text-center">
                This is a preview. Actual certificates will show real student data.
              </p>
            </div>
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
