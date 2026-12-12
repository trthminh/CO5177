/*
 * Nguồn dữ liệu duy nhất của website — chỉ cần sửa file này để cập nhật mọi trang.
 * - Link chưa có thì để null → trang tự hiển thị "Coming soon".
 * - links.notebook: đường dẫn trong repo (vd "notebooks/tabular.ipynb");
 *   link GitHub và Open in Colab được tạo tự động từ đường dẫn này.
 * - links.report: đường dẫn trong repo (vd "reports/tabular-report.pdf") hoặc URL đầy đủ.
 * - links.video: URL YouTube (Public hoặc Unlisted).
 */
window.SITE_DATA = {
  course: {
    university: "Ho Chi Minh City University of Technology (HCMUT) – VNU-HCM",
    faculty: "Faculty of Computer Science and Engineering",
    name: "Programming Foundations for Data Analysis and Visualization",
    code: "CO5177",
    semester: "Semester 261, Academic Year 2026–2027",
    lecturer: "Lê Thành Sách"
  },

  group: {
    name: "DataInsight",
    tagline: "From raw data to verified insight — tabular, text and time series.",
    githubUser: "trthminh",
    repoName: "CO5177",
    branch: "main"
  },

  // Same order as the report chapters: 1 Text, 2 Tabular, 3 Time series (keep in sync with latex/preamble.tex)
  members: [
    {
      name: "Tô Anh Phát",
      studentId: "2580894",
      github: "https://github.com/pattan99",
      role: "Chapter 1 – Text project lead"
    },
    {
      name: "Trần Lê Hoàng Long",
      studentId: "2570443",
      github: "https://github.com/m00nLeo",
      role: "Chapter 2 – Tabular project lead"
    },
    {
      name: "Trương Thanh Minh",
      studentId: "2580893",
      github: "https://github.com/trthminh",
      role: "Chapter 3 – Time series project lead"
    }
  ],

  projects: [
    {
      id: "text",
      type: "Text",
      title: "Text Data Analysis",
      summary: "Detecting spam reviews on Vietnamese e-commerce sites: is a review spam, and which kind (fake praise, shop/delivery only, or not a review at all)?",
      problem: "Supervised text classification on Vietnamese reviews, with two tasks: spam vs not spam (task 1) and four classes NO-SPAM / SPAM-1 fake review / SPAM-2 shop or delivery only / SPAM-3 not a review (task 2). Quality checks fix Unicode (NFC) and drop 13 training reviews whose identical text has conflicting labels. EDA on the training set shows strong class imbalance and that spam differs mostly in writing style (very short, no diacritics, repeated letters) and in two-syllable phrases, which leads to word 1-2 gram plus character 1-5 gram TF-IDF with a class-weighted linear SVM. Configurations are compared one change at a time on the dev set, and the final model is compared with a majority-class baseline and the five deep learning models of the original paper using macro F1 on the official test set.",
      dataset: {
        name: "UIT-ViSpamReviews v1",
        url: "https://github.com/sonlam1102/vispamdetection",
        samples: "19,870 reviews (official split: 14,306 train / 1,590 dev / 3,974 test)",
        features: "4 columns: Rating (1-5 stars), Comment (review text), Label (task 1), SpamLabel (task 2)",
        description: "Vietnamese product reviews from major e-commerce platforms, labelled by three trained annotators (Cohen's kappa 0.72 for task 1, 0.68 for task 2). Van Dinh, Luu and Nguyen, ACIIDS 2022; CC BY-NC 4.0."
      },
      owner: "Tô Anh Phát",
      status: "done",
      links: { notebook: "notebooks/text.ipynb", report: "reports/text-report.pdf", video: "https://youtu.be/d4u5N8hbYts" },
      results: [
        { model: "Baseline (always NO-SPAM), task 1", metric: "Macro F1 (test)", value: "41.9" },
        { model: "Word + char TF-IDF + Linear SVM, task 1", metric: "Macro F1 (test)", value: "84.3" },
        { model: "BERT4News (paper), task 1", metric: "Macro F1 (test)", value: "86.2" },
        { model: "PhoBERT (paper), task 1", metric: "Macro F1 (test)", value: "86.9" },
        { model: "Word + char TF-IDF + Linear SVM, task 2", metric: "Macro F1 (test)", value: "76.1" },
        { model: "PhoBERT (paper), task 2", metric: "Macro F1 (test)", value: "72.2" }
      ]
    },
    {
      id: "tabular",
      type: "Tabular",
      title: "Tabular Data Analysis",
      summary: "Predicting hotel booking cancellations from the information available when a booking is made.",
      problem: "Binary classification: predict is_canceled for bookings of a resort hotel and a city hotel in Portugal. Columns recorded after the booking (reservation status, assigned room, booking changes) are excluded to avoid leakage, duplicate rows are removed before a stratified 70/15/15 split, and all preprocessing is fitted on the training set inside a Pipeline. Scikit-learn models are compared with a majority-class baseline using PR-AUC and F1 of the cancelled class; class weights, SMOTE and a tuned decision threshold are compared for the class imbalance.",
      dataset: {
        name: "Hotel Booking Demand",
        url: "https://github.com/rfordatascience/tidytuesday/tree/master/data/2020/2020-02-11",
        samples: "119,390 bookings (85,175 after removing duplicates and invalid rows)",
        features: "32 columns: lead time, stay length, guests, meal, country, market segment, distribution channel, deposit type, agent, company, average daily rate, special requests, is_canceled (target), ...",
        description: "Bookings from the property management systems of a resort hotel (Algarve) and a city hotel (Lisbon) with arrivals between July 2015 and August 2017 (António, Almeida & Nunes, Data in Brief, 2019, CC BY 4.0; TidyTuesday 2020-02-11 version). It contains missing values in agent, company and country, about 32,000 exact duplicate rows and long-tailed numeric columns, and 37% of the bookings are cancelled."
      },
      // Optional: project-specific steps shown under "Workflow" (other projects use the generic four steps)
      workflow: [
        { title: "Data loading and checks",
          detail: "Downloaded hotels.csv (119,390 bookings, 32 columns) and removed 5 columns that are only known after booking." },
        { title: "Data quality",
          detail: "Kept missing agent / company / country as a separate category; removed 34,050 duplicate rows and 165 invalid rows, leaving 85,175 bookings (27.7% cancelled)." },
        { title: "Exploratory analysis",
          detail: "Three questions on lead time, Non Refund deposits and special requests, each compared on all rows and on de-duplicated rows." },
        { title: "Preprocessing",
          detail: "Stratified 70/15/15 split; Pipeline + ColumnTransformer fitted on train only; compared 4 missing-value and 3 outlier strategies (chose missing-as-category and log1p)." },
        { title: "Modeling",
          detail: "7 models against a baseline, a leakage experiment, class weights vs SMOTE vs tuned threshold, and RandomizedSearchCV on HistGradientBoosting." },
        { title: "Evaluation",
          detail: "Final model (tuned HistGradientBoosting, threshold 0.364) tested once: PR-AUC 0.775, F1 0.707, recall 0.775; permutation importance and error analysis." }
      ],
      owner: "Trần Lê Hoàng Long",
      status: "done", // planned | in-progress | done
      links: { notebook: "notebooks/tabular.ipynb", report: "reports/tabular-report.pdf", video: "https://youtu.be/eI8fZrkkk-U" },
      results: [
        { model: "Baseline (majority class)", metric: "PR-AUC (test)", value: "0.277" },
        { model: "HistGradientBoosting, tuned, threshold 0.364", metric: "PR-AUC (test)", value: "0.775" },
        { model: "HistGradientBoosting, tuned, threshold 0.364", metric: "F1, cancelled class (test)", value: "0.707" },
        { model: "HistGradientBoosting, tuned, threshold 0.364", metric: "Recall, cancelled class (test)", value: "0.775" },
        { model: "HistGradientBoosting, tuned, threshold 0.364", metric: "ROC-AUC (test)", value: "0.900" }
      ]
    },
    {
      id: "timeseries",
      type: "Time series",
      title: "Time Series Analysis and Forecasting",
      summary: "Forecasting hourly traffic volume on Interstate 94 (Minneapolis – St Paul, USA) from history, weather and holidays.",
      problem: "Time series regression: forecast traffic_volume one hour ahead, using only what is known at the end of the previous hour. The series is cleaned into one row per hour, split chronologically into train / validation / test (no shuffling), and explored on the training set only. The findings lead to lag, rolling, calendar, holiday and previous-hour weather features. Ridge, Random Forest and HistGradientBoosting are compared with simple baselines (same hour last week, yesterday, previous hour) using MAE, then the chosen model is tested once and extended to forecasts 1–24 hours ahead.",
      dataset: {
        name: "Metro Interstate Traffic Volume",
        url: "https://www.kaggle.com/datasets/pooriamst/metro-interstate-traffic-volume",
        samples: "48,204 hourly records (Oct 2012 – Sep 2018)",
        features: "9 columns: date_time, traffic_volume (target), holiday, temp, rain_1h, snow_1h, clouds_all, weather_main, weather_description",
        description: "Westbound I-94 traffic volume from MnDOT ATR station 301, with hourly weather and holiday information (CC BY 4.0, originally from the UCI Machine Learning Repository). The data contains duplicated and missing hours, impossible weather values and holiday names written on the midnight row only."
      },
      workflow: [
        { title: "Data loading and checks",
          detail: "Read 48,204 hourly rows; found 15.8% duplicated hours, a gap of almost a year in 2014–2015 and impossible weather values (0 K, 9,831 mm of rain in one hour)." },
        { title: "Cleaning",
          detail: "Merged duplicated hours, kept Jan 2016 – Sep 2018 (24,096 consecutive hours), set impossible values to missing, filled short gaps with the previous hour only, and spread holiday names to all 24 hours of the day." },
        { title: "Chronological split",
          detail: "Train Jan 2016 – Nov 2017, validation Dec 2017 – Apr 2018, test May – Sep 2018; all exploration uses the training set only." },
        { title: "Exploratory analysis",
          detail: "Hour of day explains 78.7% of the variation and hour × weekday 94.2%; traffic is closest to the same hour last week (r = 0.94); moderate snow lowers traffic by 21% and six major holidays by 33–48%." },
        { title: "Features and models",
          detail: "Lags 1, 2, 24 and 168 h, 24 h rolling mean and spread, sin/cos calendar, two holiday flags and previous-hour weather; Ridge, Random Forest and HistGradientBoosting tuned with TimeSeriesSplit, compared by MAE." },
        { title: "Evaluation",
          detail: "Final model (tuned HistGradientBoosting) tested once: MAE 130.8 vehicles/hour, 49% lower than the same-hour-last-week baseline (257.2); 24 h ahead MAE 173.8." }
      ],
      owner: "Trương Thanh Minh",
      status: "done",
      links: { notebook: "notebooks/timeseries.ipynb", report: "reports/timeseries-report.pdf", video: "https://youtu.be/BEAFFN4C_YE" },
      results: [
        { model: "Seasonal naive (same hour last week)", metric: "Test MAE (vehicles/hour)", value: "257.2" },
        { model: "HistGradientBoosting (tuned), final", metric: "Test MAE (vehicles/hour)", value: "130.8" },
        { model: "HistGradientBoosting, 24 h ahead", metric: "Test MAE (vehicles/hour)", value: "173.8" },
        { model: "HistGradientBoosting (tuned)", metric: "Validation MAE (vehicles/hour)", value: "185.7" },
        { model: "Ridge + hour-of-week one-hot", metric: "Validation MAE (vehicles/hour)", value: "188.9" },
        { model: "Ridge + sin/cos calendar", metric: "Validation MAE (vehicles/hour)", value: "329.1" }
      ]
    }
  ]
};
