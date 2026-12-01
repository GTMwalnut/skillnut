# Publishing (step by step)

Everything behind the Publish half of Stage 4.

## 1. Get the files where the uploader can reach them

Cloud connectors (Composio, a Google Drive connector, a YouTube connector) run in the cloud and cannot read the user's disk. In order of preference:

1. **A connector that accepts a local file by reference.** The claude.ai Google Drive connector's `create_file` takes `base64Content: "sha256:<hex>:<absolute path>"`, with `contentMimeType: video/mp4`, `disableConversionToGoogleType: true` and `parentId` set to the staging folder. Its request limit is 10,000,000 bytes after base64, so the file must be under about 7 MB. Finalize with `--crf 20` (or higher) to get there. Compute the sha256 locally first.
2. **A staging folder the user drops files into** (for example a Google Drive folder). Create it once and remember its ID. Their part takes ten seconds.
3. **A local uploader with its own credential** (for example rclone connected to their Drive once through a browser consent). Fully hands-off afterwards, but it puts a credential on their machine, so say so and let them choose.

Say which route you are taking. Before uploading, compare each staged file's size (or md5, which Drive reports) with the local copy. A mismatch means a stale version.

## 2. Upload once, as Private

With Composio: `GOOGLEDRIVE_DOWNLOAD_FILE` on the staged file returns a stored copy with an `s3url`. The path inside that URL (`<project>/.../files/<id>.mp4`) is the `s3key` that `YOUTUBE_MULTIPART_UPLOAD_VIDEO` takes in `videoFile` (`{name, mimetype, s3key}`). Upload with title, description, tags, `categoryId` (28 is Science and Technology) and `privacyStatus: private`.

Record each returned video ID immediately. Never re-run an upload to "check" it; that creates a second video.

## 3. Schedule the release, with the synthetic flag

The upload tools usually have no "publish at" field. The YouTube Data API does: update the status with a future `publishAt` while the video is private, and YouTube makes it public at that moment. Via Composio's workbench:

```python
res, err = proxy_execute("PUT", "https://www.googleapis.com/youtube/v3/videos", "youtube",
    query_params={"part": "status"},
    body={"id": VIDEO_ID, "status": {
        "privacyStatus": "private", "publishAt": "2026-10-24T12:30:00Z",
        "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True,
        "embeddable": True, "publicStatsViewable": True, "license": "youtube"}})
```

- Use the full URL; a bare `/youtube/v3/...` path returns 404 through the proxy.
- `publishAt` is UTC. Convert the user's local time (6:00 PM IST is 12:30 UTC).
- Send the full status object; fields left out can reset.
- `containsSyntheticMedia: true` marks the cloned or AI voice as altered or synthetic content. The write echoes it back, but a later read does not return it, so ask the user to confirm the box in YouTube Studio.
- Read the status back for every video (`GET videos?part=status&id=...`). A write can report success and still read back empty for a moment; re-read before re-applying.
- One Short per day. Two Shorts on related topics get spaced apart.

## 4. Remove YouTube's auto-captions

YouTube generates an automatic caption track (`trackKind: asr`) while processing. On a Short with on-screen titles, viewers then read the words twice.

- List: `GET https://www.googleapis.com/youtube/v3/captions?part=snippet&videoId=...`. Delete each `asr` track: `DELETE .../captions?id=...`.
- Timing seen in practice: tracks existed on three of five Shorts about 4 minutes after upload and on all five within 30 minutes. Two sweeps are enough, one about 5 minutes after upload and one about 30 minutes after. Schedule the second rather than polling.
- YouTube may regenerate them later; tell the user to say so if they spot doubled text.

## 5. Clean up

- Delete each staging copy **permanently** (not to Trash, which still uses storage) and confirm each now returns not found.
- Keep the user's local copies. Keep the staging folder for next time.
- Update the README table in the user's folder: file, title, ending, release time in their zone, link.

## 6. Replacing a published or scheduled Short

YouTube cannot swap a video's file. A new cut means deleting the old video (`YOUTUBE_DELETE_VIDEO` with `videoId` and `confirmDelete: true`) and uploading the new one, then scheduling it into the same slot. Ask before deleting anything already on the channel. Views and comments on the old video are lost.

## 7. Quota and rate limits

- The YouTube Data API allows about 10,000 units a day per Google project. Every connection on the same project shares it; two Composio YouTube accounts can share one pool.
- Costs: an upload is about 1,600 units; updating, deleting, listing captions and deleting a caption are about 50 each; reading a video is 1.
- A batch of five uploads with scheduling and two caption sweeps uses most of a day. If a call returns `quotaExceeded`, stop and continue after the reset (midnight Pacific; 1:30 PM IST in winter, 12:30 PM IST in summer). If something must happen before the reset (pulling a scheduled video), the user can do it in YouTube Studio.
- Google Drive returns a 403 "rate limit exceeded" on bursts; wait a couple of seconds and retry.
