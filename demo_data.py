"""TINY synthetic examples, only to prove the pipeline runs end to end.
A model trained on this is NOT meaningful. Use a real labelled dataset (see README)."""
FAKE = [
 "Earn 50000 per week from home, no experience needed. Pay registration fee to confirm your seat. Apply now on WhatsApp.",
 "Urgent hiring data entry, guaranteed income, send bank account details and Aadhaar to start immediately.",
 "Limited seats! Pay refundable security deposit and training fee, job guaranteed after payment, contact via Telegram.",
 "Work from home easy money, earn daily, no skills required, processing fee of 2000 required before joining.",
 "Congratulations you are selected, pay interview fee today only, send passport copy and OTP to our gmail.",
 "Part time online job earn 5000 per day, just pay kit charges, 100% placement guarantee, hurry last chance.",
 "Hiring immediately for foreign job, pay visa processing fee, send passport and bank details by WhatsApp.",
 "Typing job from home, guaranteed salary, registration payment needed, limited vacancies, apply within 24 hours.",
 "Easy online work, earn lakhs monthly, no interview, deposit amount to activate your account today.",
 "Urgent vacancy, call centre job, pay joining fee, share card number and password to verify profile.",
]
REAL = [
 "Software engineer needed. Requirements: Python, SQL, two years experience. Apply through our careers page. Interviews are held on site.",
 "We are hiring a staff nurse with a nursing degree and registration. Salary as per hospital scale. Send your resume to HR through the official portal.",
 "Marketing executive for our Chennai office. Responsibilities include campaign planning and reporting. Bachelor degree required.",
 "Junior accountant position. Knowledge of Tally and GST filing. Full time, benefits include health insurance and paid leave.",
 "Data analyst role in our analytics team. Strong Excel and SQL skills, communication skills. Applications close next month.",
 "Mechanical design engineer, CAD experience, three to five years, manufacturing industry. Apply with resume and portfolio.",
 "Customer support associate, rotating shifts, training provided by the company. Good English and typing skills needed.",
 "Teaching assistant for the computer science department. Master degree preferred. Submit application to the department office.",
 "Project manager for infrastructure projects, PMP certification preferred, site visits required, competitive salary and benefits.",
 "Graphic designer for a growing studio. Portfolio review followed by two interview rounds. Experience with Figma and Adobe tools.",
]
def load():
    return FAKE + REAL, [1] * len(FAKE) + [0] * len(REAL)
