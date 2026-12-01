import {
  useEffect,
  useRef,
  useState,
  type FormEvent as ReactFormEvent,
  type ChangeEvent,
  type DragEvent,
  type FormEvent,
} from "react";
import axios from "axios";
import { useNavigate, Link, useParams, useLocation } from "react-router-dom";
import {
  AlertTriangle,
  ArrowRight,
  Bandage,
  Check,
  ChevronLeft,
  ChevronRight,
  CircleHelp,
  Dog,
  Pencil,
  Trash2,
  MapPin,
  PawPrint,
  Plus,
  ShieldAlert,
  Upload,
  X,
} from "lucide-react";
import api from "../../lib/api";
import { useToast } from "../../components/ui/Toast";
import { useAuth } from "../../hooks/useAuth";

type ReportType =
  | "aggressive"
  | "sick"
  | "injured"
  | "uncollared"
  | "deceased"
  | "other";
interface ProfileUser {
  location?: { state?: string | null; district?: string | null } | null;
  state?: string | null;
  district?: string | null;
  phone_number?: string | null;
}
interface DogDetails {
  id: number;
  dog_code: string;
  state: string | null;
  district: string | null;
  area_name: string | null;
  pincode: string | null;
}
interface ReportSummary {
  id: number;
  report_type: ReportType;
  description: string | null;
  pincode: string;
  location: string;
  status: string;
  created_at: string;
}
interface UserReport extends ReportSummary {
  state?: string;
  district?: string;
  area_name?: string;
  image_filename?: string | null;
  landmark?: string;
  reporter_id?: number;
  dog_id?: number | null;
}
interface AssignableVolunteer {
  user_id: number;
  approval_status: string;
  area_name: string;
  district: string;
}
type FieldName =
  | "report_type"
  | "description"
  | "state"
  | "district"
  | "area_name"
  | "pincode"
  | "landmark"
  | "dog_code"
  | "image"
  | "phone_number";
type FieldErrors = Partial<Record<FieldName, string>>;

const reportTypes: {
  value: ReportType;
  label: string;
  detail: string;
  Icon: typeof Dog;
}[] = [
  {
    value: "aggressive",
    label: "Aggressive",
    detail: "Dog showing threatening behavior",
    Icon: ShieldAlert,
  },
  {
    value: "sick",
    label: "Sick",
    detail: "Dog appears unwell or needs care",
    Icon: AlertTriangle,
  },
  {
    value: "injured",
    label: "Injured",
    detail: "Dog has a visible injury",
    Icon: Bandage,
  },
  {
    value: "uncollared",
    label: "Uncollared",
    detail: "Dog without a collar",
    Icon: Dog,
  },
  {
    value: "deceased",
    label: "Deceased",
    detail: "Dog found deceased",
    Icon: PawPrint,
  },
  {
    value: "other",
    label: "Other",
    detail: "Something else to report",
    Icon: CircleHelp,
  },
];
const MAX_IMAGE_SIZE = 5 * 1024 * 1024;
const ACCEPTED_TYPES = ["image/jpeg", "image/png", "image/webp"];

export default function CreateReportPage() {
  const navigate = useNavigate();
  const location = useLocation();
  const reportsPath = location.pathname.startsWith("/volunteer")
    ? "/volunteer/reports"
    : location.pathname.startsWith("/admin")
      ? "/admin/reports"
      : "/user/reports";
  const { showToast } = useToast();
  const fileInput = useRef<HTMLInputElement>(null);
  const { user } = useAuth();
  const [profileLocation, setProfileLocation] = useState({
    state: user?.location?.state ?? "",
    district: user?.location?.district ?? "",
  });
  const [dogDetails, setDogDetails] = useState<DogDetails | null>(null);
  const [dogArea, setDogArea] = useState("");
  const [dogPincode, setDogPincode] = useState("");
  const [phoneNumber, setPhoneNumber] = useState<string | null>(null);
  const requestedDogId = new URLSearchParams(location.search).get("dog_id") ?? "";
  useEffect(() => {
    if (!/^\d+$/.test(requestedDogId)) return;
    let active = true;
    api
      .get<DogDetails>(`/dogs/${requestedDogId}`)
      .then(({ data }) => {
        if (!active) return;
        setDogDetails(data);
        setProfileLocation((current) => ({
          state: data.state || current.state,
          district: data.district || current.district,
        }));
        setDogArea(data.area_name || "");
        setDogPincode(data.pincode || "");
      })
      .catch(() => {
        /* Keep the report form available if dog details cannot be loaded. */
      });
    return () => {
      active = false;
    };
  }, [requestedDogId]);
  const [reportType, setReportType] = useState<ReportType | "">(() => {
    const requestedType = new URLSearchParams(location.search).get("report_type");
    return reportTypes.some(({ value }) => value === requestedType)
      ? (requestedType as ReportType)
      : "";
  });
  const [image, setImage] = useState<File | null>(null);
  const [preview, setPreview] = useState("");
  const [dragging, setDragging] = useState(false);
  const [errors, setErrors] = useState<FieldErrors>({});
  const [submitting, setSubmitting] = useState(false);

  useEffect(() => {
    let active = true;
    api
      .get<ProfileUser>("/users/me")
      .then(({ data }) => {
        if (!active) return;
        setProfileLocation({
          state: data.location?.state ?? data.state ?? "",
          district: data.location?.district ?? data.district ?? "",
        });
        setPhoneNumber(data.phone_number ?? null);
      })
      .catch(() => {
        /* Use the cached profile location when offline. */
      });
    return () => {
      active = false;
    };
  }, []);

  useEffect(
    () => () => {
      if (preview) URL.revokeObjectURL(preview);
    },
    [preview],
  );

  function validateImage(file: File | undefined) {
    if (!file) return;
    if (preview) URL.revokeObjectURL(preview);
    setImage(null);
    setPreview("");
    if (!ACCEPTED_TYPES.includes(file.type)) {
      setErrors((current) => ({
        ...current,
        image: "Choose a JPEG, PNG or WEBP image.",
      }));
      return;
    }
    if (file.size > MAX_IMAGE_SIZE) {
      setErrors((current) => ({
        ...current,
        image: "Image must be 5 MB or smaller.",
      }));
      return;
    }
    setErrors((current) => ({ ...current, image: undefined }));
    setPreview(URL.createObjectURL(file));
    setImage(file);
  }

  function handleFileChange(event: ChangeEvent<HTMLInputElement>) {
    validateImage(event.target.files?.[0]);
    event.target.value = "";
  }
  function handleDrop(event: DragEvent<HTMLDivElement>) {
    event.preventDefault();
    setDragging(false);
    validateImage(event.dataTransfer.files[0]);
  }

  function validate(form: HTMLFormElement): { data: FormData; valid: boolean } {
    const data = new FormData(form);
    const next: FieldErrors = {};
    if (!reportType) next.report_type = "Choose a report type.";
    if (reportType === "other" && !String(data.get("description") ?? "").trim())
      next.description = "Add a description for an other report.";
    for (const field of [
      "state",
      "district",
      "area_name",
      "landmark",
    ] as const) {
      if (!String(data.get(field) ?? "").trim())
        next[field] = "This field is required.";
    }
    const pincode = String(data.get("pincode") ?? "").trim();
    if (!pincode) next.pincode = "Enter the dog's PIN code.";
    else if (!/^\d{6}$/.test(pincode))
      next.pincode = "Enter a valid six digit PIN code.";
    if (image && !ACCEPTED_TYPES.includes(image.type))
      next.image = "Choose a JPEG, PNG or WEBP image.";
    else if (!image && errors.image) next.image = errors.image;
    if (!phoneNumber) {
      const enteredPhone = String(data.get("phone_number") ?? "").trim();
      const compactPhone = enteredPhone.replace(/[\s()-]/g, "");
      if (enteredPhone && !/^(?:\+91)?[6-9]\d{9}$/.test(compactPhone))
        next.phone_number = "Enter a valid 10 digit Indian mobile number.";
    }
    setErrors(next);
    return { data, valid: Object.keys(next).length === 0 };
  }

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (submitting) return;
    const { data, valid } = validate(event.currentTarget);
    if (!valid) {
      showToast("error", "Please complete the required report information before submitting.");
      return;
    }
    const body = new FormData();
    body.append("report_type", reportType);
    const description = String(data.get("description") ?? "").trim();
    if (description) body.append("description", description);
    for (const field of [
      "state",
      "district",
      "area_name",
      "pincode",
      "landmark",
    ] as const)
      body.append(field, String(data.get(field) ?? "").trim());
    const dogCode = String(data.get("dog_code") ?? "").trim();
    if (dogCode) body.append("dog_code", dogCode);
    const enteredPhone = String(data.get("phone_number") ?? "").trim();
    if (!phoneNumber && enteredPhone) {
      const digits = enteredPhone.replace(/\D/g, "");
      body.append("phone_number", `+91${digits.slice(-10)}`);
    }
    if (image) body.append("image", image);
    setSubmitting(true);
    try {
      const response = await api.post<ReportSummary>("/reports/create", body);
      showToast("success", "Your report has been submitted.");
      if (response.data?.id) {
        navigate(`${reportsPath}/${response.data.id}`, {
          state: { report: response.data },
        });
      } else navigate(reportsPath);
    } catch (error) {
      const detail =
        axios.isAxiosError(error) &&
        typeof error.response?.data?.detail === "string"
          ? error.response.data.detail
          : "We couldn't submit your report. Please try again.";
      showToast("error", detail);
    } finally {
      setSubmitting(false);
    }
  }

  function fieldError(name: FieldName) {
    return errors[name] ? (
      <p className="mt-1.5 text-sm text-rose-600" role="alert">
        {errors[name]}
      </p>
    ) : null;
  }

  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <Link
        to={reportsPath}
        className="inline-flex items-center gap-1 text-sm font-semibold text-slate-500 transition hover:text-indigo-600"
      >
        <ChevronLeft size={17} /> Back to reports
      </Link>
      <header>
        <p className="text-xs font-bold tracking-[1.5px] text-indigo-500">
          COMMUNITY CARE
        </p>
        <h1 className="mt-2 text-3xl font-extrabold tracking-tight text-slate-900">
          Report a dog
        </h1>
        <p className="mt-2 max-w-2xl text-sm leading-6 text-slate-500">
          Share what you noticed so the community can respond with care.
        </p>
      </header>
      <form
        onSubmit={submit}
        noValidate
        className="grid gap-5 lg:grid-cols-[minmax(0,1fr)_280px]"
      >
        <div className="space-y-5">
          <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
            <div className="mb-5 flex items-start gap-3">
              <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-indigo-50 text-sm font-bold text-indigo-600">
                01
              </span>
              <div>
                <h2 className="font-bold text-slate-900">What did you see?</h2>
                <p className="mt-1 text-sm text-slate-500">
                  Choose the report type that best describes the dog.
                </p>
              </div>
            </div>
            <div
              className="grid grid-cols-1 gap-3 sm:grid-cols-2 xl:grid-cols-3"
              role="radiogroup"
              aria-label="Report type"
            >
              {reportTypes.map(({ value, label, detail, Icon }) => (
                <button
                  key={value}
                  type="button"
                  role="radio"
                  aria-checked={reportType === value}
                  onClick={() => {
                    setReportType(value);
                    setErrors((current) => ({
                      ...current,
                      report_type: undefined,
                    }));
                  }}
                  className={`rounded-xl border p-4 text-left transition ${reportType === value ? "border-indigo-400 bg-indigo-50/70 ring-2 ring-indigo-100" : "border-slate-200 hover:border-indigo-200 hover:bg-slate-50"}`}
                >
                  <span
                    className={`mb-3 grid h-9 w-9 place-items-center rounded-lg ${reportType === value ? "bg-white text-indigo-600" : "bg-slate-100 text-slate-500"}`}
                  >
                    <Icon size={19} />
                  </span>
                  <span className="block text-sm font-bold text-slate-800">
                    {label}
                  </span>
                  <span className="mt-1 block text-xs leading-5 text-slate-500">
                    {detail}
                  </span>
                  {reportType === value && (
                    <Check className="absolute" size={0} aria-hidden="true" />
                  )}
                </button>
              ))}
            </div>
            {fieldError("report_type")}
            <div className="mt-5 grid gap-4 sm:grid-cols-2">
              <label className="block">
                <span className="text-sm font-semibold text-slate-700">
                  Dog code{" "}
                  <span className="font-normal text-slate-400">(optional)</span>
                </span>
                <input
                  name="dog_code"
                  maxLength={50}
                  placeholder="e.g. 600001-101"
                  defaultValue={dogDetails?.dog_code ?? ""}
                  className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 text-sm outline-none transition placeholder:text-slate-400 focus:border-indigo-400 focus:ring-4 focus:ring-indigo-50"
                />
              </label>
            </div>
            <label className="mt-4 block">
              <span className="text-sm font-semibold text-slate-700">
                Description{" "}
                <span className="font-normal text-slate-400">
                  {reportType === "other" ? "(required)" : "(optional)"}
                </span>
              </span>
              <textarea
                name="description"
                rows={4}
                maxLength={255}
                placeholder="Describe what you noticed and any details that could help..."
                onChange={() =>
                  setErrors((current) => ({
                    ...current,
                    description: undefined,
                  }))
                }
                className="mt-2 w-full resize-y rounded-xl border border-slate-200 px-3.5 py-3 text-sm outline-none transition placeholder:text-slate-400 focus:border-indigo-400 focus:ring-4 focus:ring-indigo-50"
              />
              {fieldError("description")}
            </label>
          </section>
          <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
            <div className="mb-5 flex items-start gap-3">
              <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-indigo-50 text-sm font-bold text-indigo-600">
                02
              </span>
              <div>
                <h2 className="font-bold text-slate-900">
                  Where did you spot the dog?
                </h2>
                <p className="mt-1 text-sm leading-5 text-slate-500">
                  Enter the dog's actual location. This may be different from
                  your home or profile location.
                </p>
              </div>
            </div>
            <div className="grid gap-4 sm:grid-cols-2">
              <label className="block">
                <span className="text-sm font-semibold text-slate-700">
                  State <b className="text-rose-500">*</b>
                </span>
                <input
                  name="state"
                  required
                  maxLength={100}
                  value={profileLocation.state}
                  onChange={(event) =>
                    setProfileLocation((current) => ({
                      ...current,
                      state: event.target.value,
                    }))
                  }
                  placeholder="State where spotted"
                  className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 text-sm outline-none focus:border-indigo-400 focus:ring-4 focus:ring-indigo-50"
                />
                {fieldError("state")}
              </label>
              <label className="block">
                <span className="text-sm font-semibold text-slate-700">
                  District <b className="text-rose-500">*</b>
                </span>
                <input
                  name="district"
                  required
                  maxLength={100}
                  value={profileLocation.district}
                  onChange={(event) =>
                    setProfileLocation((current) => ({
                      ...current,
                      district: event.target.value,
                    }))
                  }
                  placeholder="District where spotted"
                  className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 text-sm outline-none focus:border-indigo-400 focus:ring-4 focus:ring-indigo-50"
                />
                {fieldError("district")}
              </label>
              <label className="block">
                <span className="text-sm font-semibold text-slate-700">
                  Area name <b className="text-rose-500">*</b>
                </span>
                <input
                  name="area_name"
                  required
                  maxLength={100}
                  value={dogArea}
                  onChange={(event) => setDogArea(event.target.value)}
                  placeholder="Neighborhood or area"
                  className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 text-sm outline-none focus:border-indigo-400 focus:ring-4 focus:ring-indigo-50"
                />
                {fieldError("area_name")}
              </label>
              <label className="block">
                <span className="text-sm font-semibold text-slate-700">
                  PIN code <b className="text-rose-500">*</b>
                </span>
                <input
                  name="pincode"
                  required
                  inputMode="numeric"
                  autoComplete="off"
                  maxLength={6}
                  value={dogPincode}
                  onChange={(event) => setDogPincode(event.target.value)}
                  placeholder="Six digit PIN code"
                  className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 text-sm outline-none focus:border-indigo-400 focus:ring-4 focus:ring-indigo-50"
                />
                {fieldError("pincode")}
              </label>
            </div>
            <label className="mt-4 block">
              <span className="text-sm font-semibold text-slate-700">
                Specific location or landmark <b className="text-rose-500">*</b>
              </span>
              <textarea
                name="landmark"
                required
                rows={3}
                maxLength={1000}
                placeholder="Street, nearby landmark, or directions to where the dog was seen"
                className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 text-sm outline-none focus:border-indigo-400 focus:ring-4 focus:ring-indigo-50"
              />
              {fieldError("landmark")}
            </label>
            {/* <p className="mt-3 flex gap-2 rounded-xl bg-indigo-50/70 p-3 text-xs leading-5 text-indigo-800">
              <MapPin size={16} className="mt-0.5 shrink-0" />
              Your profile only fills in state and district for convenience.
              Please confirm or edit them and enter the dog's area, PIN code,
              and exact location above.
            </p> */}
          </section>
          {!phoneNumber && (
            <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
              <label className="block">
                <span className="text-sm font-semibold text-slate-700">
                  Phone number <span className="font-normal text-slate-400">(optional)</span>
                </span>
                <input
                  name="phone_number"
                  type="tel"
                  inputMode="tel"
                  autoComplete="tel-national"
                  maxLength={16}
                  placeholder="98765 43210"
                  onChange={() => setErrors((current) => ({ ...current, phone_number: undefined }))}
                  className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 text-sm outline-none focus:border-indigo-400 focus:ring-4 focus:ring-indigo-50"
                />
                <p className="mt-1.5 text-xs text-slate-500">We’ll save this to your profile for future reports.</p>
                {errors.phone_number && <p className="mt-1.5 text-sm text-rose-600" role="alert">{errors.phone_number}</p>}
              </label>
            </section>
          )}
          <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
            <div className="mb-5 flex items-start gap-3">
              <span className="grid h-9 w-9 shrink-0 place-items-center rounded-xl bg-indigo-50 text-sm font-bold text-indigo-600">
                03
              </span>
              <div>
                <h2 className="font-bold text-slate-900">Add a photo</h2>
                <p className="mt-1 text-sm text-slate-500">
                  Optional · one image, up to 5 MB
                </p>
              </div>
            </div>
            {preview ? (
              <div className="relative overflow-hidden rounded-xl border border-slate-200">
                <img
                  src={preview}
                  alt="Selected report"
                  className="max-h-72 w-full object-contain bg-slate-50"
                />
                <button
                  type="button"
                  onClick={() => {
                    setImage(null);
                    setPreview("");
                    setErrors((current) => ({ ...current, image: undefined }));
                  }}
                  className="absolute right-3 top-3 grid h-9 w-9 place-items-center rounded-full bg-white text-slate-600 shadow hover:text-rose-600"
                  aria-label="Remove selected image"
                >
                  <X size={18} />
                </button>
                <p className="px-3 py-2 text-xs text-slate-500">
                  {image?.name}
                </p>
              </div>
            ) : (
              <div
                onDragOver={(event) => {
                  event.preventDefault();
                  setDragging(true);
                }}
                onDragLeave={() => setDragging(false)}
                onDrop={handleDrop}
                className={`rounded-xl border border-dashed p-6 text-center transition ${dragging ? "border-indigo-400 bg-indigo-50" : "border-slate-300 bg-slate-50/70"}`}
              >
                <Upload className="mx-auto text-indigo-500" size={24} />
                <p className="mt-3 text-sm font-semibold text-slate-700">
                  Drop an image here, or{" "}
                  <button
                    type="button"
                    onClick={() => fileInput.current?.click()}
                    className="text-indigo-600 underline underline-offset-2"
                  >
                    browse files
                  </button>
                </p>
                <p className="mt-1 text-xs text-slate-500">
                  JPEG, PNG or WEBP · max 5 MB
                </p>
                <input
                  ref={fileInput}
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  onChange={handleFileChange}
                  className="sr-only"
                  aria-label="Upload a report image"
                />
              </div>
            )}
            {fieldError("image")}
          </section>
          <div className="flex flex-col-reverse gap-3 sm:flex-row sm:justify-end">
            <Link
              to={reportsPath}
              className="inline-flex items-center justify-center rounded-xl border border-slate-200 bg-white px-5 py-3 text-sm font-semibold text-slate-600 hover:bg-slate-50"
            >
              Cancel
            </Link>
            <button
              type="submit"
              disabled={submitting}
              className="inline-flex items-center justify-center gap-2 rounded-xl bg-indigo-600 px-6 py-3 text-sm font-semibold text-white shadow-lg shadow-indigo-600/20 transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:opacity-60"
            >
              {submitting ? "Submitting report…" : "Submit report"}
              <Upload size={16} />
            </button>
          </div>
        </div>
        <aside className="h-fit rounded-2xl border border-indigo-100 bg-indigo-50/70 p-5">
          <div className="grid h-10 w-10 place-items-center rounded-xl bg-white text-indigo-600">
            <PawPrint size={20} />
          </div>
          <h2 className="mt-4 font-bold text-slate-900">
            Thank you for looking out
          </h2>
          <p className="mt-2 text-sm leading-6 text-slate-600">
            Your report helps local people understand where a dog may need
            support.
          </p>
          <div className="mt-4 border-t border-indigo-100 pt-4 text-xs leading-5 text-slate-500">
            Please share the location where you actually saw the dog. Only state
            and district may be suggested from your profile.
          </div>
        </aside>
      </form>
    </div>
  );
}

const reportLabels: Record<ReportType, string> = {
  aggressive: "Aggressive",
  sick: "Sick",
  injured: "Injured",
  uncollared: "Uncollared",
  deceased: "Deceased",
  other: "Other",
};

export function UserReportsPage() {
  const location = useLocation();
  const isAdmin = location.pathname.startsWith("/admin");
  const reportsPath = isAdmin
    ? "/admin/reports"
    : location.pathname.startsWith("/volunteer")
    ? "/volunteer/reports"
    : "/user/reports";
  const [reports, setReports] = useState<UserReport[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState(false);
  const [page, setPage] = useState(1);
  const [hasNextPage, setHasNextPage] = useState(false);
  const [assignedReportIds, setAssignedReportIds] = useState<number[]>([]);
  const [reportTypeFilter, setReportTypeFilter] = useState<ReportType | "">("");
  const [statusFilter, setStatusFilter] = useState("");
  const [pincodeFilter, setPincodeFilter] = useState("");
  const pageSize = 12;
  useEffect(() => {
    let active = true;
    setLoading(true);
    setLoadError(false);
    api
      .get<UserReport[]>(isAdmin ? "/reports/" : "/reports/me", {
        params: isAdmin ? {
          limit: pageSize,
          offset: (page - 1) * pageSize,
          ...(reportTypeFilter ? { report_type: reportTypeFilter } : {}),
          ...(statusFilter ? { status: statusFilter } : {}),
          ...(pincodeFilter.length === 6 ? { pincode: pincodeFilter } : {}),
        } : { limit: 100 },
      })
      .then(async ({ data }) => {
        if (!active) return;
        const currentReports = data ?? [];
        setReports(currentReports);
        setHasNextPage(isAdmin && currentReports.length === pageSize);
        if (isAdmin) {
          const assignmentChecks = await Promise.all(currentReports.map(async (report) => {
            try {
              const { data: assignments } = await api.get("/assignments/", {
                params: { report_id: report.id, limit: 1, offset: 0 },
              });
              return Array.isArray(assignments) && assignments.length > 0 ? report.id : null;
            } catch {
              return null;
            }
          }));
          if (active) setAssignedReportIds(assignmentChecks.filter((reportId): reportId is number => reportId !== null));
        }
      })
      .catch(() => { if (active) setLoadError(true); })
      .finally(() => { if (active) setLoading(false); });
    return () => { active = false; };
  }, [isAdmin, page, reportTypeFilter, statusFilter, pincodeFilter]);
  return (
    <div className="mx-auto max-w-5xl space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-xs font-bold tracking-[1.5px] text-indigo-500">
            COMMUNITY UPDATES
          </p>
          <h1 className="mt-2 text-3xl font-extrabold text-slate-900">
            {isAdmin ? "Community reports" : "My reports"}
          </h1>
          <p className="mt-2 text-sm text-slate-500">
            {isAdmin ? "Review reports submitted by the community." : "Reports you have submitted to Dog Territory."}
          </p>
        </div>
        <Link
          to={`${reportsPath}/create`}
          className="report-dog-action inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-indigo-600/20 transition hover:bg-indigo-700"
        >
          <Plus size={17} strokeWidth={2.4} />
          Report a dog
          <ArrowRight size={16} />
        </Link>
      </header>
      {isAdmin && (
        <section aria-label="Filter community reports" className="grid gap-3 rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:grid-cols-2 lg:grid-cols-[1fr_1fr_1fr_auto]">
          <label className="text-xs font-semibold text-slate-600">Report type
            <select value={reportTypeFilter} onChange={(event) => { setReportTypeFilter(event.target.value as ReportType | ""); setPage(1); }} className="mt-1.5 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm font-normal text-slate-800">
              <option value="">All types</option>
              {Object.entries(reportLabels).map(([value, label]) => <option key={value} value={value}>{label}</option>)}
            </select>
          </label>
          <label className="text-xs font-semibold text-slate-600">Status
            <select value={statusFilter} onChange={(event) => { setStatusFilter(event.target.value); setPage(1); }} className="mt-1.5 w-full rounded-xl border border-slate-200 bg-white px-3 py-2.5 text-sm font-normal capitalize text-slate-800">
              <option value="">All statuses</option><option value="pending">Pending</option><option value="in_progress">In progress</option><option value="resolved">Resolved</option><option value="rejected">Rejected</option>
            </select>
          </label>
          <label className="text-xs font-semibold text-slate-600">PIN code
            <input inputMode="numeric" maxLength={6} value={pincodeFilter} onChange={(event) => { setPincodeFilter(event.target.value.replace(/\D/g, "").slice(0, 6)); setPage(1); }} placeholder="Exact 6 digit PIN" className="mt-1.5 w-full rounded-xl border border-slate-200 px-3 py-2.5 text-sm font-normal text-slate-800 placeholder:text-slate-400" />
          </label>
          <button type="button" onClick={() => { setReportTypeFilter(""); setStatusFilter(""); setPincodeFilter(""); setPage(1); }} className="self-end rounded-xl border border-slate-200 px-4 py-2.5 text-sm font-semibold text-slate-600 hover:bg-slate-50">Clear filters</button>
          {pincodeFilter.length > 0 && pincodeFilter.length !== 6 && <p className="text-xs text-slate-500 sm:col-span-2 lg:col-span-4">Enter all 6 digits to filter by PIN code.</p>}
        </section>
      )}
      {loading ? (
        <p className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
          Loading your reports…
        </p>
      ) : loadError ? (
        <p
          role="alert"
          className="rounded-2xl border border-rose-200 bg-white p-8 text-center text-sm text-rose-700"
        >
          We couldn't load your reports. Please try again.
        </p>
      ) : reports.length === 0 ? (
        <section className="rounded-2xl border border-slate-200 bg-white p-10 text-center">
          <PawPrint className="mx-auto text-indigo-500" />
          <h2 className="mt-3 font-bold text-slate-900">{isAdmin ? "No matching reports" : "No reports yet"}</h2>
          <p className="mt-1 text-sm text-slate-500">
            {isAdmin ? "Try changing or clearing the filters." : "Your submitted reports will appear here."}
          </p>
          <Link
            to={`${reportsPath}/create`}
            className="report-dog-action mt-4 inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white shadow-lg shadow-indigo-600/20 transition hover:bg-indigo-700"
          >
            <Plus size={17} strokeWidth={2.4} />
            Report a dog
            <ArrowRight size={16} />
          </Link>
        </section>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2">
          {reports.map((report) => (
            <Link
              key={report.id}
              to={`${reportsPath}/${report.id}`}
              className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:border-indigo-200 hover:shadow-md"
            >
              <div className="flex items-start justify-between gap-3">
                <span className="font-bold text-slate-900">
                  {reportLabels[report.report_type]}
                </span>
                <div className="flex flex-wrap justify-end gap-2">
                  {isAdmin && assignedReportIds.includes(report.id) && <span className="rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-semibold text-emerald-700">Assignment created</span>}
                  <span className="rounded-full bg-indigo-50 px-2.5 py-1 text-xs font-semibold capitalize text-indigo-700">
                    {report.status.replaceAll("_", " ")}
                  </span>
                </div>
              </div>
              <p className="mt-2 line-clamp-2 text-sm text-slate-600">
                {report.description || "No additional description"}
              </p>
              <p className="mt-3 flex items-center gap-1.5 text-xs text-slate-500">
                <MapPin size={14} />
                {[report.location, report.landmark, report.pincode].filter(Boolean).join(", ")}
              </p>
              <p className="mt-3 text-xs text-slate-400">
                Submitted{" "}
                {new Date(report.created_at).toLocaleDateString("en-IN", {
                  day: "numeric",
                  month: "short",
                  year: "numeric",
                })}
              </p>
            </Link>
          ))}
        </div>
      )}
      {isAdmin && !loading && !loadError && <nav aria-label="Reports pages" className="flex items-center justify-between border-t border-slate-200 pt-5">
        <p className="text-xs text-slate-500">Showing {reports.length} results</p>
        <div className="flex items-center gap-2">
          <button type="button" disabled={page === 1} onClick={() => setPage((current) => Math.max(1, current - 1))} className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-white disabled:cursor-not-allowed disabled:opacity-40" aria-label="Previous page"><ChevronLeft size={18} /></button>
          <span className="px-2 text-sm font-medium text-[#101d43]">{page}</span>
          <button type="button" disabled={!hasNextPage} onClick={() => setPage((current) => current + 1)} className="rounded-lg border border-slate-200 p-2 text-slate-600 hover:bg-white disabled:cursor-not-allowed disabled:opacity-40" aria-label="Next page"><ChevronRight size={18} /></button>
        </div>
      </nav>}
    </div>
  );
}

export function UserReportDetailsPage() {
  const { id } = useParams();
  const location = useLocation();
  const isAdmin = location.pathname.startsWith("/admin");
  const reportsPath = isAdmin
    ? "/admin/reports"
    : location.pathname.startsWith("/volunteer")
    ? "/volunteer/reports"
    : "/user/reports";
  const [report, setReport] = useState<UserReport | null>(
    () => (location.state as { report?: UserReport } | null)?.report ?? null,
  );
  const [loading, setLoading] = useState(!report);
  const [notFound, setNotFound] = useState(false);
  const [editing, setEditing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [creatingAssignment, setCreatingAssignment] = useState(false);
  const [assignmentCreated, setAssignmentCreated] = useState(false);
  const [assignmentFormOpen, setAssignmentFormOpen] = useState(false);
  const [assignmentTitle, setAssignmentTitle] = useState("");
  const [assignmentDescription, setAssignmentDescription] = useState("");
  const [assignmentType, setAssignmentType] = useState("rescue");
  const [assignmentPriority, setAssignmentPriority] = useState("normal");
  const [assignedTo, setAssignedTo] = useState("");
  const [volunteers, setVolunteers] = useState<AssignableVolunteer[]>([]);
  const [editType, setEditType] = useState<ReportType>("other");
  const [editDescription, setEditDescription] = useState("");
  const [editPincode, setEditPincode] = useState("");
  const [editLandmark, setEditLandmark] = useState("");
  const { showToast } = useToast();
  const navigate = useNavigate();
  useEffect(() => {
    if (!id || report?.id === Number(id)) return;
    const reportRequest = isAdmin
      ? api.get<UserReport>(`/reports/${id}`).then(({ data }) => data)
      : api.get<UserReport[]>("/reports/me").then(({ data }) => data.find((item) => item.id === Number(id)) ?? null);
    reportRequest
      .then((found) => {
        setReport(found);
        if (found) {
          setEditType(found.report_type);
          setEditDescription(found.description ?? "");
          setEditPincode(found.pincode ?? "");
          setEditLandmark(found.landmark ?? "");
          setAssignmentTitle(`${reportLabels[found.report_type]} follow-up`);
          setAssignmentDescription(found.description ?? "");
          setAssignmentType(found.report_type === "sick" || found.report_type === "injured" ? "medical_care" : found.report_type === "uncollared" ? "dog_identification" : "rescue");
        }
        setNotFound(!found);
      })
      .catch(() => setNotFound(true))
      .finally(() => setLoading(false));
  }, [id, report?.id, isAdmin]);

  useEffect(() => {
    if (!isAdmin) return;
    api.get<AssignableVolunteer[]>("/volunteers/", { params: { limit: 100, offset: 0 } })
      .then(({ data }) => setVolunteers(data.filter((volunteer) => volunteer.approval_status === "approved")))
      .catch((error) => console.error("Failed to load approved volunteers", error));
  }, [isAdmin]);

  async function createAssignment(event: ReactFormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!report || creatingAssignment) return;
    setCreatingAssignment(true);
    try {
      await api.post("/assignments/", {
        report_id: report.id,
        title: assignmentTitle.trim(),
        description: assignmentDescription.trim() || null,
        task_type: assignmentType,
        priority: assignmentPriority,
        assigned_to: assignedTo ? Number(assignedTo) : null,
      });
      setAssignmentCreated(true);
      showToast("success", "Assignment created from this report.");
    } catch (error) {
      const detail = axios.isAxiosError(error) && typeof error.response?.data?.detail === "string"
        ? error.response.data.detail
        : "We couldn't create the assignment. Please try again.";
      showToast("error", detail);
    } finally {
      setCreatingAssignment(false);
    }
  }

  function startEditing() {
    if (!report) return;
    setEditType(report.report_type);
    setEditDescription(report.description ?? "");
    setEditPincode(report.pincode ?? "");
    setEditLandmark(report.landmark ?? "");
    setEditing(true);
  }

  async function saveEdits(event: ReactFormEvent<HTMLFormElement>) {
    event.preventDefault();
    if (!report || saving) return;
    const pincode = editPincode.trim();
    if (!/^\d{6}$/.test(pincode)) {
      showToast("error", "Enter a valid six digit PIN code.");
      return;
    }
    setSaving(true);
    try {
      await api.patch(`/reports/${report.id}`, {
        report_type: editType,
        description: editDescription.trim() || null,
        pincode,
        landmark: editLandmark.trim(),
      });
      setReport({ ...report, report_type: editType, description: editDescription.trim() || null, pincode, landmark: editLandmark.trim() });
      setEditing(false);
      showToast("success", "Your report has been updated.");
    } catch (error) {
      const detail = axios.isAxiosError(error) && typeof error.response?.data?.detail === "string"
        ? error.response.data.detail
        : "We couldn't update your report. Please try again.";
      showToast("error", detail);
    } finally {
      setSaving(false);
    }
  }

  async function deleteReport() {
    if (!report || deleting) return;
    if (!window.confirm("Delete this report? This action cannot be undone.")) return;
    setDeleting(true);
    try {
      await api.delete(`/reports/${report.id}`);
      showToast("success", "Your report has been deleted.");
      navigate(reportsPath);
    } catch (error) {
      const detail = axios.isAxiosError(error) && typeof error.response?.data?.detail === "string"
        ? error.response.data.detail
        : "We couldn't delete your report. Please try again.";
      showToast("error", detail);
    } finally {
      setDeleting(false);
    }
  }
  return (
    <div className="mx-auto max-w-3xl space-y-5">
      <Link
        to={reportsPath}
        className="inline-flex items-center gap-1 text-sm font-semibold text-slate-500 hover:text-indigo-600"
      >
        <ChevronLeft size={17} /> Back to reports
      </Link>
      {loading ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
          Loading report…
        </div>
      ) : notFound || !report ? (
        <div className="rounded-2xl border border-slate-200 bg-white p-8 text-center">
          <h1 className="font-bold text-slate-900">Report not found</h1>
          <Link
            to={reportsPath}
            className="mt-3 inline-block text-sm font-semibold text-indigo-600"
          >
            Return to your reports
          </Link>
        </div>
      ) : (
        <>
          <header>
            <p className="text-xs font-bold tracking-[1.5px] text-indigo-500">
              REPORT DT-R{String(report.id).padStart(4, "0")}
            </p>
            <h1 className="mt-2 text-3xl font-extrabold text-slate-900">
              {reportLabels[report.report_type]}
            </h1>
            <p className="mt-2 text-sm text-slate-500">
              Submitted{" "}
              {new Date(report.created_at).toLocaleDateString("en-IN", {
                day: "numeric",
                month: "long",
                year: "numeric",
              })}
            </p>
          </header>
          <section className="space-y-5 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
            <div className="flex flex-wrap items-center justify-between gap-4">
              <div className="flex flex-wrap items-center gap-4">
              <span className="text-xs font-bold uppercase tracking-wide text-slate-400">
                Status
              </span>
              <p className="mt-1 inline-block rounded-full bg-indigo-50 px-3 py-1 text-sm font-semibold capitalize text-indigo-700">
                {report.status.replaceAll("_", " ")}
              </p>
              </div>
              {!editing && !isAdmin && <div className="flex gap-2">
                <button type="button" onClick={startEditing} className="inline-flex items-center gap-2 rounded-lg border border-slate-200 px-3 py-2 text-sm font-semibold text-slate-700 hover:border-indigo-200 hover:text-indigo-700"><Pencil size={15}/> Edit</button>
                <button type="button" onClick={deleteReport} disabled={deleting} className="inline-flex items-center gap-2 rounded-lg border border-rose-200 px-3 py-2 text-sm font-semibold text-rose-600 hover:bg-rose-50 disabled:opacity-60"><Trash2 size={15}/> {deleting ? "Deleting…" : "Delete"}</button>
              </div>}
            </div>
            {editing ? <form onSubmit={saveEdits} className="space-y-4 border-t border-slate-100 pt-5">
              <label className="block text-sm font-bold text-slate-700">Report type<select value={editType} onChange={(event) => setEditType(event.target.value as ReportType)} className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 text-sm font-normal">{reportTypes.map(({value,label}) => <option key={value} value={value}>{label}</option>)}</select></label>
              <label className="block text-sm font-bold text-slate-700">Description<textarea value={editDescription} onChange={(event) => setEditDescription(event.target.value)} maxLength={255} rows={4} className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 text-sm font-normal"/></label>
              <div className="grid gap-4 sm:grid-cols-2"><label className="block text-sm font-bold text-slate-700">PIN code<input value={editPincode} onChange={(event) => setEditPincode(event.target.value)} inputMode="numeric" maxLength={6} className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 text-sm font-normal"/></label><label className="block text-sm font-bold text-slate-700">Landmark<input value={editLandmark} onChange={(event) => setEditLandmark(event.target.value)} maxLength={255} className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 text-sm font-normal"/></label></div>
              <div className="flex justify-end gap-2"><button type="button" onClick={() => setEditing(false)} className="rounded-lg px-4 py-2 text-sm font-semibold text-slate-600">Cancel</button><button type="submit" disabled={saving} className="rounded-lg bg-indigo-600 px-4 py-2 text-sm font-semibold text-white disabled:opacity-60">{saving ? "Saving…" : "Save changes"}</button></div>
            </form> : <>
            <div>
              <h2 className="text-sm font-bold text-slate-700">Description</h2>
              <p className="mt-1 text-sm text-slate-600">
                {report.description || "No additional description provided."}
              </p>
            </div>
            <div>
              <h2 className="text-sm font-bold text-slate-700">
                Dog's reported location
              </h2>
              <p className="mt-1 flex items-start gap-2 text-sm text-slate-600">
                <MapPin size={16} className="mt-0.5 shrink-0 text-indigo-500" />
                {[
                  report.location,
                  report.area_name,
                  report.district,
                  report.state,
                  report.pincode,
                ]
                  .filter(Boolean)
                  .join(", ")}
              </p>
            </div>
            </>}
          </section>
          {isAdmin && <section className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:p-7">
            <h2 className="text-lg font-bold text-slate-900">Create an assignment</h2>
            <p className="mt-1 text-sm text-slate-500">Turn this report into a task for a volunteer to handle.</p>
            {assignmentCreated ? <p className="mt-4 rounded-xl bg-emerald-50 p-4 text-sm font-semibold text-emerald-700">Assignment created and is available to volunteers.</p> : assignmentFormOpen ? <form onSubmit={createAssignment} className="mt-4 grid gap-4 sm:grid-cols-2">
              <label className="text-sm font-semibold text-slate-700">Assignment title<input required minLength={3} maxLength={150} value={assignmentTitle} onChange={(event) => setAssignmentTitle(event.target.value)} className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 font-normal" /></label>
              <label className="text-sm font-semibold text-slate-700">Task type<select value={assignmentType} onChange={(event) => setAssignmentType(event.target.value)} className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 font-normal"><option value="dog_identification">Dog identification</option><option value="registration">Registration</option><option value="rescue">Rescue</option><option value="transport">Transport</option><option value="vaccination">Vaccination</option><option value="sterilization">Sterilization</option><option value="medical_care">Medical care</option><option value="feeding">Feeding</option><option value="other">Other</option></select></label>
              <label className="text-sm font-semibold text-slate-700">Priority<select value={assignmentPriority} onChange={(event) => setAssignmentPriority(event.target.value)} className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 font-normal"><option value="low">Low</option><option value="normal">Normal</option><option value="high">High</option><option value="urgent">Urgent</option></select></label>
              <label className="text-sm font-semibold text-slate-700">Assign to volunteer (optional)<select value={assignedTo} onChange={(event) => setAssignedTo(event.target.value)} className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 font-normal"><option value="">Leave open for volunteers</option>{volunteers.map((volunteer) => <option key={volunteer.user_id} value={volunteer.user_id}>Volunteer #{volunteer.user_id} · {volunteer.area_name}, {volunteer.district}</option>)}</select></label>
              <label className="text-sm font-semibold text-slate-700 sm:col-span-2">Assignment description<textarea value={assignmentDescription} onChange={(event) => setAssignmentDescription(event.target.value)} rows={4} className="mt-2 w-full rounded-xl border border-slate-200 px-3.5 py-3 font-normal" placeholder="Add instructions or context for the volunteer" /></label>
              <p className="text-xs text-slate-500 sm:col-span-2">Linked report: #{report.id}. The assignment starts as open; choosing a volunteer assigns it to that person.</p>
              <div className="flex items-end gap-2"><button type="submit" disabled={creatingAssignment || !assignmentTitle.trim()} className="rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white hover:bg-indigo-700 disabled:opacity-60">{creatingAssignment ? "Creating…" : "Create assignment"}</button><button type="button" onClick={() => setAssignmentFormOpen(false)} disabled={creatingAssignment} className="rounded-xl border border-slate-200 px-5 py-3 text-sm font-semibold text-slate-600 hover:bg-slate-50 disabled:opacity-60">Cancel</button></div>
            </form> : <button type="button" onClick={() => setAssignmentFormOpen(true)} className="mt-4 rounded-xl bg-indigo-600 px-5 py-3 text-sm font-semibold text-white hover:bg-indigo-700">Create assignment</button>}
          </section>}
        </>
      )}
    </div>
  );
}
