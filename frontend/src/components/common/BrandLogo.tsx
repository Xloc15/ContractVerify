import "./brand-logo.css";

/** Đường dẫn duy nhất tới logo CVfy; nơi khác dùng logo phải lấy từ đây. */
export const BRAND_LOGO_SRC = "/brand/logocvfy.jpg";

export default function BrandLogo() {
  return <img className="cvfy-logo" src={BRAND_LOGO_SRC} alt="ContractVerify — CVfy" width={192} height={64} decoding="async" />;
}
