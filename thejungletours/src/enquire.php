<?php
// Receives the enquiry form: emails it and keeps a CSV copy outside the web root.
// ADMIN EMAIL: enquiries are sent to this address. Separate more than one with commas.
$to = '__EMAIL__';
if ($_SERVER['REQUEST_METHOD'] !== 'POST') { header('Location: index.html'); exit; }
function f($k) { $v = $_POST[$k] ?? ''; return is_string($v) ? trim(preg_replace('/[\r\n\t]+/', ' ', substr($v, 0, 300))) : ''; }
if (f('website') !== '') { header('Location: thank-you.html'); exit; } // spam trap: no conversion
$name = f('name'); $phone = f('phone');
if ($name === '' || !preg_match('/^\+?[0-9 ()-]{10,18}$/', $phone)) {
  http_response_code(422);
  exit('Please go back and enter your name and a valid phone number.');
}
$keys = ['name','phone','email','park','date','people','taxi_resort','page','gclid','gbraid','wbraid','utm_source','utm_medium','utm_campaign','utm_term','utm_content'];
$row = [date('c')]; $body = '';
foreach ($keys as $k) {
  $v = f($k);
  if ($k === 'taxi_resort') { $v = $v === 'yes' ? 'Yes' : 'No'; }
  $body .= "$k: $v\n";
  $row[] = preg_match('/^[=+\-@]/', $v) ? "'$v" : $v; // stop spreadsheet formula injection
}
// Stored in a file on this server (no database), one level above the public web folder.
$root = $_SERVER['DOCUMENT_ROOT'];
$dir = preg_replace('#/(public_html|htdocs|www)(/.*)?$#', '', $root);
if ($dir === $root) { $dir = dirname($root); }
$saved = false;
$fh = @fopen($dir . '/jungle-leads.csv', 'a');
if ($fh) {
  flock($fh, LOCK_EX);
  if (fstat($fh)['size'] === 0) { fputcsv($fh, ['Submitted at', 'Name', 'Phone', 'Email', 'Park', 'Safari date', 'Travellers', 'Taxi and resort', 'Page', 'gclid', 'gbraid', 'wbraid', 'utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'], ',', '"', ''); }
  $saved = fputcsv($fh, $row, ',', '"', '') !== false;
  fclose($fh);
}
$host = preg_replace('/^www\./', '', parse_url('__DOMAIN__', PHP_URL_HOST));
$sent = mail($to, 'New safari enquiry: ' . f('park'), $body, "From: website@$host\r\nContent-Type: text/plain; charset=UTF-8");
if (!$saved && !$sent) { http_response_code(500); exit('Sorry, we could not receive your enquiry. Please call or WhatsApp us.'); }
header('Location: thank-you.html?ok=1');
