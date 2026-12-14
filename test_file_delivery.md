Phase 1 — Document upload and listing
First phase
Order	File	Changes
1	client/components/upload_form.py	Remove visibility selection, remove visibility from upload request, validate the new response fields, display review and processing status.
2	client/components/document_card.py	Replace visibility and verification displays with review status, rejection information, and processing status.
3	client/pages/admin_dashboard.py	Update document listing integration, pagination/status handling, and upload/listing feedback.

Acceptance criteria
- Admin can upload PDF and TXT files.
- Upload request sends only title, category ID, and file.
- Newly uploaded documents show pending review.
- Processing status is displayed independently.
- Document listing matches the FastAPI response schema.
Phase 2 — Document metadata editing
Order	File	Changes
4	client/components/document_card.py	Add an edit interface for document title and category.
5	client/pages/admin_dashboard.py	Connect editing to PATCH /api/documents/{id} and refresh the document list.

Acceptance criteria
- Admin can edit a document title.
- Admin can change its category.
- Category changes correctly reflect the backend's reprocessing and pending-review behavior.
- Invalid updates display useful errors.
Phase 3 — Document deletion
Order	File	Changes
6	client/pages/admin_dashboard.py	Add deletion confirmation and connect DELETE /api/documents/{id}.

Acceptance criteria
- Admin can delete a document.
- Admin must confirm before deletion.
- The document disappears from the list after successful deletion.
- API errors are handled correctly.
Phase 4 — Document approval and rejection
Core review workflow
Order	File	Changes
7	client/components/document_card.py	Add review-status presentation and review-related information.
8	client/pages/admin_dashboard.py	Add approval and rejection actions.
9	client/pages/admin_dashboard.py	Add rejection category selection and optional rejection explanation.

Acceptance criteria
- Pending, approved, and rejected statuses are displayed correctly.
- Only eligible documents show approval/rejection actions.
- Approval calls POST /api/documents/{id}/approve.
- Rejection calls POST /api/documents/{id}/reject.
- Rejection category and reason are submitted correctly.
- Processing failures are clearly displayed.
Phase 5 — Approval revocation and file re-upload
Order	File	Changes
10	client/pages/admin_dashboard.py	Add approval revocation action.
11	client/pages/admin_dashboard.py	Add replacement-file upload interface.

Acceptance criteria
- Admin can revoke an approved document.
- Revocation returns the document to pending review.
- Admin can replace an existing document's file.
- Re-upload preserves document ID, title, and category.
- Re-upload requires a fresh review.
Phase 6 — Preview and download
Order	File	Changes
12	client/pages/admin_dashboard.py	Add authenticated preview and download requests.
13	client/components/document_card.py	Add preview and download controls to each document card.

Acceptance criteria
- Admin can preview supported documents.
- Admin can download uploaded documents.
- Requests include the admin bearer token.
- Unauthorized access and missing files are handled correctly.
Phase 7 — Integration fixes and final verification
Order	File	Changes
14	client/pages/admin_dashboard.py	Resolve remaining API integration issues.
15	client/components/upload_form.py	Resolve upload-specific integration issues.
16	client/components/document_card.py	Resolve display and interaction issues.
17	client/app.py	Only change if application-level navigation or session handling requires it.

Final workflow tests
- [ ] Upload a new document.
- [ ] List and inspect documents.
- [ ] Edit title and category.
- [ ] Delete a document.
- [ ] Approve a pending document.
- [ ] Reject a pending document.
- [ ] Revoke an approved document.
- [ ] Re-upload a rejected document.
- [ ] Preview a document.
- [ ] Download a document.
- [ ] Verify session expiration and unauthorized requests.
- [ ] Verify the UI reflects the backend's actual document state.

Files involved — quick reference
client/

components/upload_form.py

components/document_card.py

pages/admin_dashboard.py

app.py Only if necessary



Primary files: 3

Conditional file: 1

Working rules
1. We follow the numbered order above.
2. Before modifying a file, inspect its current GitHub version.
3. We work on one task at a time.
4. We test each task before proceeding.
5. We preserve existing functionality and folder structure.
6. No public/private or old verification-status UI.
7. No unrelated student-facing features or React work.
Progress tracker
Streamlit implementation
0/11



[ ] 1. Upload form update
[ ] 2. Document card status update
[ ] 3. Document listing integration
[ ] 4. Metadata editing
[ ] 5. Document deletion
[ ] 6. Approval and rejection UI
[ ] 7. Approval revocation
[ ] 8. Document re-upload
[ ] 9. Preview and download
[ ] 10. Integration fixes
[ ] 11. Final workflow verification