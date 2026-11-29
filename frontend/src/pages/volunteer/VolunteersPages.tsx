import { Link, useParams } from "react-router-dom";
import { volunteers } from "../../data/mockData";
import {
  Avatar,
  BackLink,
  PageHeader,
  Pagination,
  SelectField,
  StatusBadge,
} from "../../components/app/shared/Shared";

export function VolunteersPage() {
  return (
    <>
      <PageHeader
        eyebrow="PEOPLE WHO CARE"
        title="Community volunteers"
        description="Meet the people helping care for neighborhood dogs."
      />
      <div className="directory-summary">
        <div>
          <strong>24</strong>
          <span>active volunteers</span>
          <i>·</i>
          <span>6 service areas</span>
        </div>
        <span className="summary-note">
          Care grows stronger when we work together.
        </span>
      </div>
      <section className="panel directory-panel">
        <div className="filter-toolbar">
          <div className="search-box">
            <span>⌕</span>
            <input
              aria-label="Search volunteers"
              placeholder="Search by name or service area..."
            />
          </div>
          <SelectField
            label="approval status"
            options={["Approved", "Pending"]}
          />
          <SelectField
            label="service area"
            options={[
              ...new Set(volunteers.map((volunteer) => volunteer.serviceArea)),
            ]}
          />
          <button className="filter-button">
            ☷ <span>More filters</span>
          </button>
        </div>
        <div className="volunteer-grid">
          {volunteers.map((volunteer) => (
            <Link
              to={`/volunteers/${volunteer.id}`}
              className="volunteer-card"
              key={volunteer.id}
            >
              <div className="volunteer-card-top">
                <Avatar name={volunteer.avatar} size="large" />
                <StatusBadge status={volunteer.approvalStatus} />
              </div>
              <h2>{volunteer.username}</h2>
              <p>{volunteer.email}</p>
              <div className="volunteer-card-area">
                <span>⌖</span>
                <div>
                  <small>SERVICE AREA</small>
                  <strong>{volunteer.serviceArea}</strong>
                </div>
              </div>
              <div className="volunteer-card-footer">
                <span>
                  Joined{" "}
                  {new Date(`${volunteer.joined}T12:00:00`).toLocaleDateString(
                    "en-IN",
                    { month: "short", year: "numeric" },
                  )}
                </span>
                <b>View profile →</b>
              </div>
            </Link>
          ))}
        </div>
        <Pagination />
      </section>
    </>
  );
}

export function VolunteerDetailsPage() {
  const id = Number(useParams().id);
  const volunteer = volunteers.find((item) => item.id === id) ?? volunteers[0];
  return (
    <>
      <BackLink to="/volunteers" />
      <PageHeader
        eyebrow="COMMUNITY VOLUNTEER"
        title={volunteer.username}
        description="A neighbor helping make the community kinder."
      />
      <div className="volunteer-profile-grid">
        <section className="panel volunteer-profile-card">
          <div className="volunteer-profile-cover">
            <span>🐾</span>
          </div>
          <div className="volunteer-profile-main">
            <Avatar name={volunteer.avatar} size="large" />
            <div>
              <h2>{volunteer.username}</h2>
              <p>Community volunteer</p>
            </div>
            <StatusBadge status={volunteer.approvalStatus} />
          </div>
          <div className="volunteer-profile-details">
            <div>
              <small>EMAIL</small>
              <strong>{volunteer.email}</strong>
            </div>
            <div>
              <small>PHONE NUMBER</small>
              <strong>{volunteer.phoneNumber}</strong>
            </div>
            <div>
              <small>SERVICE AREA</small>
              <strong>{volunteer.serviceArea}</strong>
            </div>
            <div>
              <small>AVAILABILITY</small>
              <strong>{volunteer.availability}</strong>
            </div>
            <div>
              <small>MEMBER SINCE</small>
              <strong>
                {new Date(`${volunteer.joined}T12:00:00`).toLocaleDateString(
                  "en-IN",
                  { day: "numeric", month: "long", year: "numeric" },
                )}
              </strong>
            </div>
            <div>
              <small>APPROVAL STATUS</small>
              <StatusBadge status={volunteer.approvalStatus} />
            </div>
          </div>
        </section>
        <aside className="panel volunteer-impact">
          <span>♡</span>
          <h2>Care starts close to home.</h2>
          <p>
            Volunteers like {volunteer.username.split(" ")[0]} make a meaningful
            difference for the dogs and neighbors in {volunteer.serviceArea}.
          </p>
          <Link to="/dogs">Explore neighborhood dogs →</Link>
        </aside>
      </div>
    </>
  );
}
