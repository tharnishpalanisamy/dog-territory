import { useEffect, useState } from "react";
import { Link, useParams } from "react-router-dom";
import api from "../../lib/api";
import { Avatar, BackLink, PageHeader, StatusBadge } from "../../components/app/shared/Shared";

interface Volunteer { id: number; user_id: number; username?: string | null; email?: string | null; phone_number: string; state: string; district: string; area_name: string; pincode: string; service_pincodes?: string[]; availability: string; approval_status: string; created_at?: string; }

export function VolunteersPage() {
  const [rows, setRows] = useState<Volunteer[]>([]);
  const [search, setSearch] = useState("");
  const [offset, setOffset] = useState(0);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  useEffect(() => { let active = true; setLoading(true); setError(""); api.get<Volunteer[]>("/volunteers/nearby", { params: { limit: 20, offset, search: search || undefined } }).then(({ data }) => { if (active) setRows(data); }).catch(() => { if (active) setError("Volunteer directory could not be loaded."); }).finally(() => { if (active) setLoading(false); }); return () => { active = false; }; }, [offset, search]);
  return <><PageHeader eyebrow="PEOPLE WHO CARE" title="Community volunteers" description="Meet approved volunteers serving your area."/><section className="panel directory-panel"><div className="filter-toolbar"><input aria-label="Search volunteers" placeholder="Search by name or service area..." value={search} onChange={event => { setOffset(0); setSearch(event.target.value); }}/></div>{error && <p role="alert">{error}</p>}{loading ? <p role="status">Loading volunteers…</p> : rows.length === 0 ? <p>No volunteers found nearby.</p> : <div className="volunteer-grid">{rows.map(volunteer => <Link to={`/user/volunteers/${volunteer.id}`} className="volunteer-card" key={volunteer.id}><div className="volunteer-card-top"><Avatar name={volunteer.username || `Volunteer ${volunteer.user_id}`} size="large"/><StatusBadge status={volunteer.approval_status}/></div><h2>{volunteer.username || `Volunteer #${volunteer.user_id}`}</h2><p>{volunteer.email || "Approved community volunteer"}</p><div className="volunteer-card-area"><small>SERVICE AREA</small><strong>{volunteer.area_name}, {volunteer.district}</strong></div><div className="volunteer-card-footer"><span>{volunteer.availability}</span><b>View profile →</b></div></Link>)}</div>}<div className="flex justify-center gap-3 py-4"><button disabled={offset === 0} onClick={() => setOffset(Math.max(0, offset - 20))}>Previous</button><button disabled={rows.length < 20} onClick={() => setOffset(offset + 20)}>Next</button></div></section></>;
}

export function VolunteerDetailsPage() {
  const id = Number(useParams().id);
  const [volunteer, setVolunteer] = useState<Volunteer | null>(null);
  const [error, setError] = useState("");
  useEffect(() => { let active = true; api.get<Volunteer>(`/volunteers/${id}`).then(({ data }) => { if (active) setVolunteer(data); }).catch(() => { if (active) setError("Volunteer profile could not be loaded."); }); return () => { active = false; }; }, [id]);
  if (!volunteer) return <p role={error ? "alert" : "status"}>{error || "Loading volunteer…"}</p>;
  const name = volunteer.username || `Volunteer #${volunteer.user_id}`;
  return <><BackLink to="/user/volunteers"/><PageHeader eyebrow="COMMUNITY VOLUNTEER" title={name} description="A neighbor helping make the community kinder."/><div className="volunteer-profile-grid"><section className="panel volunteer-profile-card"><div className="volunteer-profile-main"><Avatar name={name} size="large"/><div><h2>{name}</h2><p>Community volunteer</p></div><StatusBadge status={volunteer.approval_status}/></div><div className="volunteer-profile-details"><div><small>EMAIL</small><strong>{volunteer.email || "Not provided"}</strong></div><div><small>PHONE NUMBER</small><strong>{volunteer.phone_number}</strong></div><div><small>SERVICE AREA</small><strong>{volunteer.area_name}, {volunteer.district}, {volunteer.state} · {volunteer.pincode}</strong></div><div><small>AVAILABILITY</small><strong>{volunteer.availability}</strong></div><div><small>SERVICE PINCODES</small><strong>{volunteer.service_pincodes?.join(", ") || volunteer.pincode}</strong></div></div></section></div></>;
}
