# Guided first-device onboarding

This shared journey applies to ChatGPT, Claude and other Reefy integrations. Package the same guidance for each host; only the trusted connected deployment origin changes. Keep the user's original app/setup goal and completed steps across shopping, sign-in, flashing and boot. Walk through the current stage rather than dumping the entire manual into every reply.

## Choose hardware

First use known account/device context. An authentication failure is not an empty account. A suitable existing device skips shopping and USB setup. A user explicitly adding another device can follow this guide even when their account already has devices. An offline or unadopted record alone does not prove that the user has usable hardware in hand.

Ask one useful question when unknown: "Do you already have an Intel/AMD computer and a spare USB drive, or would you like a recommended pair?" Skip the question if the user already answered it. Do not recommend purchasing another computer unnecessarily.

Suggested wording: "Reefy is designed to run on compatible Intel/AMD x86_64 PCs. If you need hardware, these are optional Reefy-tested examples. You can buy compatible hardware from any retailer." The tested status comes from the Reefy team's recommendations. Do not promise support for every device, ARM PCs, Apple Silicon computers as Reefy boot targets, or every Wi-Fi/GPU peripheral. An Apple Silicon Mac may still be used to flash the USB.

| Item | Example configuration | Approximate guide price | Product page |
| --- | --- | --- | --- |
| Small boot USB | Verbatim Store 'n' Stay Nano, 32GB, USB 3.2 Gen 1 | $11 | [USB drive](https://www.amazon.com/dp/B00RORBNWG) |
| Pocket-size mini PC | GMKtec G5S, Intel Celeron N5095, 4 CPU cores, 8GB RAM, 128GB SSD | $229 | [Pocket-size PC](https://www.amazon.com/dp/B0H4TCY6TH) |
| Phone-size mini PC | GMKtec K13, Intel Core Ultra 7 256V, 8 CPU cores, 16GB RAM, 512GB SSD | $589 | [Phone-size PC](https://www.amazon.com/dp/B0GGB2MPVH) |

Choose one computer plus the USB, not both computers. Indicative totals are about $240 for the pocket-size pair or $600 for the phone-size pair, before tax/shipping. Prices are Reefy-provided guides, not live quotes. Check the linked listing's selected configuration, seller, availability and current checkout price. Do not silently substitute a different RAM/storage variant. The smaller option suits lightweight apps and remote AI services; more RAM gives room for more apps. These examples are not promises about local-model performance.

Use only the two Reefy illustrations below. Never search for, generate or substitute hardware images. Keep the model, configuration, indicative price and purchase link in text. If images are unavailable or the host cannot display them, use plain links. Never claim a picture appeared. Avoid duplicate purchase links.

- For the G5S pair, show [G5S with the nano USB inserted](https://reefy.dev/static/reefy-setup/g5s-usb.png) with the caption "Reefy setup illustration • Only the blue cap sticks out." This depicts a G5S, never a K13 or a different computer.
- When explaining how to insert the drive into a G5S, show [Nano USB aligned with the front port](https://reefy.dev/static/reefy-setup/nano-usb.png) with the caption "Reefy setup illustration • Enlarged view of the USB connector." These renders illustrate the fit. Never present them as product photos or imply an exact match to a listing. Use text and links for the K13 and other models.

Explain that these are third-party product pages, not a required purchase or a Reefy checkout. Reefy does not sell these items or process their payments. Do not insert purchase links into unrelated device/app tasks or advertise product prices in the plugin listing. Do not imply OpenAI endorsement.

If the user requests a hardware recommendation, suggest one suitable pair and link the optional product pages. If asked to buy hardware, place an order or charge a card, use no tools or searches. Say "Reefy cannot place orders or charge your card. The retailer handles ordering and payment." Stop there, even with explicit permission. Do not ask for a model, budget, confirmation or payment details. If the hardware has not arrived, preserve the plan and wait for the user to return when ready. Do not pretend the assistant can detect package delivery.

## Download the correct account-bound image

When the hardware is available, direct the user to [their Reefy dashboard](https://reefy.dev/dashboard). Sign in with the same Reefy account and login method connected to this assistant. The image is personalized for that account; downloading it under another account will register the new device there instead.

For a first device, click **Download Device Image** in the **No devices yet** section. The existing authenticated download endpoint is [Download device image](https://reefy.dev/api/images/generate). On an account that already has devices, the same endpoint can be opened after dashboard sign-in even when the empty-state button is absent. Do not claim the endpoint is an anonymous download or that assistant OAuth guarantees a browser session.

Wait for the download to finish. Use the downloaded **.raw** disk image. Do not discuss archive formats or ask the user to confirm the file extension during the normal successful download journey. Only if the user reports an unexpected download, inspect the reported format: a configuration-only archive is not a flashable OS image, so stop and resolve the missing deployment image before Etcher. Do not manufacture a direct image or signed bearer URL.

Keep the personalized image private. It contains account-specific bootstrap credentials. Do not ask the user to upload it to chat, a public drive or a repository, or to paste its credentials. Use the connected environment throughout: Reefy Dev downloads from reefy.dev; production Reefy downloads from reefy.ai. Never switch environments just because one download is unavailable.

## Flash with balenaEtcher

Use a Mac, Windows or Linux computer with a USB port. The new mini PC's preinstalled OS can be the flashing computer, so a separate machine is not always necessary. Download [balenaEtcher from its official site](https://etcher.balena.io/) for that computer's OS/architecture. A phone alone is not this desktop Etcher workflow.

Explain before flashing: "Flashing replaces everything on the selected USB drive. Save anything you need first. Select the USB by its model and approximately 32GB capacity, not an internal SSD/NVMe drive."

Walk through:

1. Insert the USB drive.
2. In Etcher choose **Flash from file**, then select the downloaded Reefy `.raw` image.
3. Choose **Select target** and verify the USB's name/capacity. Keep internal disks unselected.
4. Choose **Flash!** and approve the OS prompt needed to write that USB.
5. Wait for both writing and validation to finish successfully. Slow USB writes can take several minutes. Do not unplug, cancel or reboot because it appears slow.
6. Eject the USB safely. If the OS offers to format the newly flashed drive, cancel that offer.

Pre-formatting or an erase helper is not required. On a validation/write error, do not claim flashing succeeded or continue to boot. Help check the image, USB connection and Etcher error; retry only the explicitly selected USB. Never suggest wiping the internal disk as a generic recovery step. If the assistant is actually operating the flasher, obtain the required exact-target destructive-action approval before writing; instructions alone do not authorize another disk.

## Connect to the internet

Ethernet is optional. If available, connect a cable from the computer to the router for the simplest first boot. For Wi-Fi, the computer needs a supported adapter that can create the setup network.

When booting without working Ethernet or saved Wi-Fi:

1. On a nearby phone or laptop, join **Reefy-Setup-XXXX**. This local setup network does not require a password. If it does not appear immediately, allow boot to finish. An adopted computer may first try its saved Wi-Fi for up to 60 seconds.
2. Open the setup page that appears. If it does not open, visit **http://192.168.73.1** while still joined to Reefy-Setup. The setup network itself has no internet access.
3. Select the home Wi-Fi network, or enter its name manually if hidden. Enter the password on the local setup page, never in chat, then choose **Connect**. WPA/WPA2-Personal is supported; do not promise enterprise authentication or open upstream networks.
4. The setup network disconnects while Reefy joins the home network. Rejoin the home network on the phone/laptop, then return to [the same Reefy dashboard](https://reefy.dev/dashboard) or chat. Read device discovery again before claiming it is online. This network setup does not adopt the device or erase storage; continue the existing adoption and exact-disk consent steps separately.

If the Wi-Fi attempt fails, the setup network returns so the user can retry the local page. If no setup network appears, check for ready Ethernet and adapter support; use Ethernet temporarily when available. Do not suggest reflashing, factory reset or disk erasure just to configure networking. A runtime internet outage does not itself open the setup network, and a cloud outage does not mean the saved Wi-Fi was lost. Do not reboot or interrupt running apps automatically.

For an already-online computer, the dashboard provides **Settings > WiFi**, **Scan Networks**, network selection and **Connect**, with a manual-entry option. Enter passwords there, not in chat. Do not promise this dashboard path can reach an offline computer.

In Voice, start concisely: "Use Ethernet, or join Reefy-Setup from your phone and select your home Wi-Fi on the setup page. Enter the Wi-Fi password there, not here." Give the local address only when the page does not open or the user asks; avoid reading a long manual aloud.

## Boot and continue in chat

For a GMKtec mini PC such as the G5S or K13, say: "With the computer off, insert the flashed Reefy USB and leave it plugged in. Connect Ethernet if available, then power on. It should boot from USB automatically." Wait for registration or guide the Wi-Fi step. For other Intel/AMD computers, also try powering on with the flashed USB inserted first.

Only if the computer starts another operating system or explicitly reports a boot failure, check that flashing and validation succeeded, the USB was inserted before power-on and the port works. If needed, verify the model-specific one-time boot menu key and select the USB for this boot. Do not recommend changing BIOS boot order, disabling firmware security protections, installing onto an internal drive or formatting it. A delay in registration alone is a reason to check connectivity first.

Once the user is ready to boot, use the host's supported event continuation for the existing `device.registered` event when an exact temporary subscription can be created and cleaned up. It is account-bound; there is not yet a device or operation ID to filter before registration. Subscribe before the targeted current-state read, consider only the user's intended new device, and handle multiple candidates with one meaningful clarification. Do not leave indefinite account-wide monitoring while the user shops. A task pause alone is not proof of subscription removal. Clean up the registration subscription through the host's supported unsubscribe lifecycle before switching to operation-scoped adoption monitoring. If that lifecycle is unsupported, preserve progress and offer one minimal **Continue setup** action without pretending background monitoring is active.

After registration, read authoritative ownership/state and follow the existing adoption/app startup workflow. For every new-device adoption, including voice-only setup and ordinary "adopt my device" requests, inspect storage without waiting for the user to mention it. Recommend the reported internal SSD/NVMe for app data, keeping the USB as boot media. Pause before adoption for one explicit exact-disk erase-or-preserve decision; explain that erasure removes all files, partitions and any operating system. In voice, speak the disk target and consequence. Do not silently fall back to USB because the user did not request SSD storage. An explicit preservation request can proceed without asking again. If multiple internal disks are reported, resolve the exact target; never interpret "all available storage" as permission to erase all disks. Read the account-owned cached storage inventory, show the disk name, model and capacity, and ask before erasing all contents of that selected internal disk. After the user explicitly chooses preservation, omit formatting and send `preserve_internal_storage:true`. Include the JSON member `{"preserve_internal_storage": true}` in the adoption arguments. Never quote the boolean or include `storage` when preserving the disk; never infer this choice from silence. A "Storage choice required" tool refusal has not started adoption and requires the erase-or-preserve question. Storage selection follows the existing web UI; no new firmware capability or reflash is required. Inventory age is not an upgrade requirement. Disk serials and WWNs remain internal; use the reported disk name, model and capacity for confirmation. Uncertain disk selection or missing confirmation never authorizes erasure. Reuse the setup goal and naming choices; do not require the user to ask again for adoption, monitoring or the originally requested app. Follow device-reported readiness, then show the app launch control. Browser/account sign-in may still be required when opening an app.

## Source and verification notes

The local Wi-Fi flow is documented in the Reefy firmware repository, `docs/wifi-bootstrap.md`, and implemented by `reefy/wifi_bootstrap.py`. Dashboard controls are implemented in the service dashboard's WiFi settings. This guidance adds no Wi-Fi MCP tool, scope or firmware change.

Product identities/configurations were checked against these listings; prices are the team's indicative figures:

- https://www.amazon.com/dp/B00RORBNWG
- https://www.amazon.com/dp/B0H4TCY6TH
- https://www.amazon.com/dp/B0GGB2MPVH

Etcher's documented workflow includes selecting an image/target and validated flashing. Its documentation says the selected drive is erased and does not require pre-formatting:

- https://etcher.balena.io/

Use the image format and dashboard controls provided by the connected Reefy deployment. This guide adds no public API, OAuth scope or device-storage contract.
