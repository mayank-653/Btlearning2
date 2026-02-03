import { useState, useEffect, useRef } from "react";
import { useNavigate, useParams, Link } from "react-router-dom";
import { Button } from "../components/ui/button";
import { 
  GraduationCap, 
  Download,
  ArrowLeft,
  Award,
  Share2,
  CheckCircle
} from "lucide-react";
import { toast } from "sonner";
import axios from "axios";
import { API } from "../App";

export default function Certificate({ auth }) {
  const navigate = useNavigate();
  const { certificateId } = useParams();
  const [certificate, setCertificate] = useState(null);
  const [template, setTemplate] = useState(null);
  const [loading, setLoading] = useState(true);
  const certificateRef = useRef(null);

  useEffect(() => {
    fetchData();
  }, [certificateId]);

  const fetchData = async () => {
    try {
      const [certResponse, templateResponse] = await Promise.all([
        axios.get(`${API}/certificates/${certificateId}`),
        axios.get(`${API}/certificate-template`)
      ]);
      setCertificate(certResponse.data);
      setTemplate(templateResponse.data);
    } catch (error) {
      toast.error("Certificate not found");
      navigate('/dashboard');
    }
    setLoading(false);
  };

  const handleDownload = () => {
    const t = template || {};
    const printWindow = window.open('', '_blank');
    printWindow.document.write(`
      <!DOCTYPE html>
      <html>
        <head>
          <title>Certificate - ${certificate.course_title}</title>
          <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:wght@400;500;600;700&family=Outfit:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&family=Georgia&display=swap" rel="stylesheet">
          <style>
            * { margin: 0; padding: 0; box-sizing: border-box; }
            body { 
              font-family: '${t.font_family || 'Outfit'}', sans-serif;
              background: white;
            }
            .certificate {
              width: 1000px;
              height: 700px;
              margin: 0 auto;
              padding: 40px;
              background: ${t.background_color || '#F8FAFC'};
              ${t.background_image_url ? `background-image: url(${t.background_image_url}); background-size: cover; background-position: center;` : ''}
              border: 8px ${t.border_style || 'solid'} ${t.border_color || '#0F52BA'};
              position: relative;
            }
            .certificate::before {
              content: '';
              position: absolute;
              inset: 12px;
              border: 2px solid ${t.secondary_color || '#00A896'};
              pointer-events: none;
            }
            .header {
              text-align: center;
              margin-bottom: 30px;
            }
            .logo {
              display: flex;
              align-items: center;
              justify-content: center;
              gap: 10px;
              margin-bottom: 20px;
            }
            .logo-icon {
              width: 50px;
              height: 50px;
              background: ${t.primary_color || '#0F52BA'};
              border-radius: 10px;
              display: flex;
              align-items: center;
              justify-content: center;
              color: white;
              font-size: 24px;
            }
            .logo-img {
              height: 50px;
              object-fit: contain;
            }
            .logo-text {
              font-size: 28px;
              font-weight: 700;
              color: ${t.text_color || '#0F172A'};
            }
            .title {
              font-size: 42px;
              font-weight: 700;
              color: ${t.primary_color || '#0F52BA'};
              text-transform: uppercase;
              letter-spacing: 4px;
              margin-bottom: 10px;
            }
            .subtitle {
              font-size: 18px;
              color: #64748B;
            }
            .content {
              text-align: center;
              padding: 20px 60px;
            }
            .presented-to {
              font-size: 16px;
              color: #64748B;
              margin-bottom: 15px;
            }
            .name {
              font-family: 'Playfair Display', serif;
              font-size: 48px;
              font-weight: 600;
              color: ${t.text_color || '#0F172A'};
              margin-bottom: 20px;
              border-bottom: 3px solid ${t.secondary_color || '#00A896'};
              display: inline-block;
              padding-bottom: 10px;
            }
            .description {
              font-size: 16px;
              color: #475569;
              line-height: 1.6;
              margin-bottom: 15px;
            }
            .course-name {
              font-size: 24px;
              font-weight: 600;
              color: ${t.primary_color || '#0F52BA'};
              margin-bottom: 30px;
            }
            .footer {
              display: flex;
              justify-content: space-between;
              align-items: flex-end;
              margin-top: 40px;
              padding: 0 40px;
            }
            .date-section, .cert-section {
              text-align: center;
            }
            .signature-line {
              width: 200px;
              border-top: 2px solid ${t.text_color || '#0F172A'};
              margin-bottom: 8px;
            }
            .signature-img {
              height: 40px;
              margin-bottom: 5px;
            }
            .label {
              font-size: 12px;
              color: #64748B;
              text-transform: uppercase;
              letter-spacing: 1px;
            }
            .value {
              font-size: 14px;
              color: ${t.text_color || '#0F172A'};
              font-weight: 500;
              margin-top: 5px;
            }
            .cert-number {
              font-family: 'JetBrains Mono', monospace;
              font-size: 14px;
              background: #F1F5F9;
              padding: 8px 16px;
              border-radius: 6px;
              color: ${t.primary_color || '#0F52BA'};
            }
            .seal {
              width: 80px;
              height: 80px;
              background: linear-gradient(135deg, ${t.accent_color || '#F59E0B'} 0%, ${t.accent_color || '#F59E0B'}dd 100%);
              border-radius: 50%;
              display: flex;
              align-items: center;
              justify-content: center;
              color: white;
              font-size: 32px;
              box-shadow: 0 4px 12px rgba(217, 119, 6, 0.3);
            }
            .seal-img {
              width: 50px;
              height: 50px;
              object-fit: contain;
            }
            @media print {
              body { -webkit-print-color-adjust: exact; print-color-adjust: exact; }
              .certificate { margin: 0; }
            }
          </style>
        </head>
        <body>
          <div class="certificate">
            <div class="header">
              <div class="logo">
                ${t.logo_url ? `<img src="${t.logo_url}" alt="Logo" class="logo-img" />` : `<div class="logo-icon">🎓</div>`}
                <span class="logo-text">${t.academy_name || 'BT Academy'}</span>
              </div>
              <h1 class="title">${t.title_text || 'Certificate of Completion'}</h1>
              <p class="subtitle">${t.subtitle_text || 'This is to certify that'}</p>
            </div>
            
            <div class="content">
              <p class="presented-to">This certificate is proudly presented to</p>
              <h2 class="name">${certificate.user_name}</h2>
              <p class="description">
                ${t.description_text || 'for successfully completing all the requirements and demonstrating proficiency in'}
              </p>
              <h3 class="course-name">${certificate.course_title}</h3>
            </div>
            
            <div class="footer">
              <div class="date-section">
                <div class="signature-line"></div>
                <p class="label">Date of Completion</p>
                <p class="value">${new Date(certificate.completion_date).toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })}</p>
              </div>
              
              ${t.show_seal !== false ? `
                <div class="seal">
                  ${t.seal_image_url ? `<img src="${t.seal_image_url}" alt="Seal" class="seal-img" />` : '🏆'}
                </div>
              ` : ''}
              
              <div class="cert-section">
                ${t.signature_image_url ? `<img src="${t.signature_image_url}" alt="Signature" class="signature-img" />` : ''}
                <div class="signature-line"></div>
                <p class="value">${t.signature_name || 'BT Academy'}</p>
                <p class="label">${t.signature_title || 'Director of Education'}</p>
              </div>
            </div>
            
            <div style="text-align: center; margin-top: 20px;">
              <p class="cert-number">${certificate.certificate_number}</p>
            </div>
          </div>
          <script>
            window.onload = function() {
              window.print();
            }
          </script>
        </body>
      </html>
    `);
    printWindow.document.close();
  };

  const handleShare = async () => {
    const verifyUrl = `${window.location.origin}/verify/${certificate.certificate_number}`;
    
    if (navigator.share) {
      try {
        await navigator.share({
          title: `Certificate - ${certificate.course_title}`,
          text: `I've completed ${certificate.course_title} at BT Academy! Verify my certificate:`,
          url: verifyUrl
        });
      } catch (error) {
        console.log('Share cancelled');
      }
    } else {
      navigator.clipboard.writeText(verifyUrl);
      toast.success("Certificate link copied to clipboard!");
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center bg-[#F8FAFC]">
        <div className="animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-[#0F52BA]"></div>
      </div>
    );
  }

  if (!certificate) return null;

  return (
    <div className="min-h-screen bg-[#F8FAFC]" data-testid="certificate-page">
      {/* Navigation */}
      <nav className="glass sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <Link to="/" className="flex items-center space-x-2">
              <GraduationCap className="h-8 w-8 text-[#0F52BA]" />
              <span className="text-xl font-bold text-[#0F172A]" style={{ fontFamily: 'Outfit' }}>
                BT Academy
              </span>
            </Link>

            <Button 
              variant="ghost" 
              onClick={() => navigate('/dashboard')}
              className="text-[#64748B] hover:text-[#0F172A]"
            >
              <ArrowLeft className="h-4 w-4 mr-2" /> Dashboard
            </Button>
          </div>
        </div>
      </nav>

      <main className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Actions */}
        <div className="flex justify-between items-center mb-8">
          <div>
            <h1 className="text-2xl font-bold text-[#0F172A]" style={{ fontFamily: 'Outfit' }}>
              Your Certificate
            </h1>
            <p className="text-[#64748B]">Congratulations on completing the course!</p>
          </div>
          <div className="flex space-x-3">
            <Button 
              variant="outline"
              onClick={handleShare}
              className="border-[#E2E8F0]"
              data-testid="share-btn"
            >
              <Share2 className="h-4 w-4 mr-2" /> Share
            </Button>
            <Button 
              onClick={handleDownload}
              className="bg-[#0F52BA] hover:bg-[#0F52BA]/90 text-white btn-press"
              data-testid="download-btn"
            >
              <Download className="h-4 w-4 mr-2" /> Download
            </Button>
          </div>
        </div>

        {/* Certificate Preview */}
        <div 
          ref={certificateRef}
          className="rounded-2xl p-8 border-8 relative shadow-xl animate-slide-up"
          style={{
            backgroundColor: template?.background_color || '#F8FAFC',
            borderColor: template?.border_color || '#0F52BA',
            borderStyle: template?.border_style || 'solid',
            fontFamily: template?.font_family || 'Outfit',
            backgroundImage: template?.background_image_url ? `url(${template.background_image_url})` : 'linear-gradient(135deg, #F8FAFC 0%, #E0F2FE 100%)',
            backgroundSize: 'cover',
            backgroundPosition: 'center'
          }}
        >
          {/* Inner Border */}
          <div 
            className="absolute inset-3 border-2 rounded-xl pointer-events-none"
            style={{ borderColor: template?.secondary_color || '#00A896' }}
          />

          {/* Header */}
          <div className="text-center mb-8 relative z-10">
            <div className="flex items-center justify-center space-x-3 mb-6">
              {template?.logo_url ? (
                <img src={template.logo_url} alt="Logo" className="h-14 object-contain" />
              ) : (
                <div 
                  className="w-14 h-14 rounded-xl flex items-center justify-center"
                  style={{ backgroundColor: template?.primary_color || '#0F52BA' }}
                >
                  <GraduationCap className="h-8 w-8 text-white" />
                </div>
              )}
              <span 
                className="text-3xl font-bold"
                style={{ color: template?.text_color || '#0F172A', fontFamily: template?.font_family || 'Outfit' }}
              >
                {template?.academy_name || 'BT Academy'}
              </span>
            </div>
            <h2 
              className="text-4xl font-bold tracking-[0.2em] uppercase mb-2"
              style={{ color: template?.primary_color || '#0F52BA', fontFamily: template?.font_family || 'Outfit' }}
            >
              {template?.title_text || 'Certificate of Completion'}
            </h2>
            <p className="text-[#64748B]">{template?.subtitle_text || 'This is to certify that'}</p>
          </div>

          {/* Content */}
          <div className="text-center mb-8 relative z-10">
            <p className="text-[#64748B] mb-4">This certificate is proudly presented to</p>
            <h3 
              className="text-5xl font-semibold mb-6 pb-4 border-b-4 inline-block"
              style={{ 
                color: template?.text_color || '#0F172A',
                borderColor: template?.secondary_color || '#00A896',
                fontFamily: 'Playfair Display, serif'
              }}
            >
              {certificate.user_name}
            </h3>
            <p className="text-[#475569] mb-4 max-w-2xl mx-auto">
              {template?.description_text || 'for successfully completing all the requirements and demonstrating proficiency in'}
            </p>
            <h4 
              className="text-2xl font-semibold"
              style={{ color: template?.primary_color || '#0F52BA', fontFamily: template?.font_family || 'Outfit' }}
            >
              {certificate.course_title}
            </h4>
          </div>

          {/* Footer */}
          <div className="flex justify-between items-end mt-12 relative z-10">
            <div className="text-center">
              <div 
                className="w-48 border-t-2 mb-2"
                style={{ borderColor: template?.text_color || '#0F172A' }}
              />
              <p className="text-xs text-[#64748B] uppercase tracking-wider">Date of Completion</p>
              <p className="font-medium" style={{ color: template?.text_color || '#0F172A' }}>
                {new Date(certificate.completion_date).toLocaleDateString('en-US', { 
                  year: 'numeric', 
                  month: 'long', 
                  day: 'numeric' 
                })}
              </p>
            </div>

            {/* Seal */}
            {template?.show_seal !== false && (
              <div 
                className="w-20 h-20 rounded-full flex items-center justify-center shadow-lg"
                style={{ 
                  background: `linear-gradient(135deg, ${template?.accent_color || '#F59E0B'} 0%, ${template?.accent_color || '#F59E0B'}dd 100%)`
                }}
              >
                {template?.seal_image_url ? (
                  <img src={template.seal_image_url} alt="Seal" className="w-12 h-12 object-contain" />
                ) : (
                  <Award className="h-10 w-10 text-white" />
                )}
              </div>
            )}

            <div className="text-center">
              {template?.signature_image_url && (
                <img src={template.signature_image_url} alt="Signature" className="h-10 mx-auto mb-1" />
              )}
              <div 
                className="w-48 border-t-2 mb-2"
                style={{ borderColor: template?.text_color || '#0F172A' }}
              />
              <p className="font-medium" style={{ color: template?.text_color || '#0F172A' }}>
                {template?.signature_name || 'BT Academy'}
              </p>
              <p className="text-xs text-[#64748B]">
                {template?.signature_title || 'Director of Education'}
              </p>
            </div>
          </div>

          {/* Certificate Number */}
          <div className="text-center mt-6 relative z-10">
            <p 
              className="font-mono text-sm px-4 py-2 rounded-lg inline-block"
              style={{ 
                backgroundColor: '#F1F5F9',
                color: template?.primary_color || '#0F52BA'
              }}
            >
              {certificate.certificate_number}
            </p>
          </div>
        </div>

        {/* Verification Info */}
        <div className="mt-8 bg-white rounded-xl p-6 border border-[#E2E8F0]">
          <div className="flex items-start space-x-4">
            <div className="w-10 h-10 rounded-lg bg-[#D1FAE5] flex items-center justify-center flex-shrink-0">
              <CheckCircle className="h-5 w-5 text-[#059669]" />
            </div>
            <div>
              <h4 className="font-semibold text-[#0F172A] mb-1" style={{ fontFamily: 'Outfit' }}>
                Verified Certificate
              </h4>
              <p className="text-sm text-[#64748B] mb-2">
                This certificate can be verified using the certificate number above.
              </p>
              <p className="text-sm">
                Verification URL:{' '}
                <a 
                  href={`/verify/${certificate.certificate_number}`}
                  className="text-[#0F52BA] hover:underline font-mono"
                  target="_blank"
                  rel="noopener noreferrer"
                >
                  {window.location.origin}/verify/{certificate.certificate_number}
                </a>
              </p>
            </div>
          </div>
        </div>
      </main>
    </div>
  );
}
