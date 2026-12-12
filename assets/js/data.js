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
      problem: "Supervised text classification on Vietnamese reviews, with two tasks: spam vs not spam (task 1) and four classes NO-SPAM / SPAM-1 fake review / SPAM-2 shop or delivery only / SPAM-3 not a review (task 2). EDA is done on the training set only and shows that standard text cleaning erases many spam signals (emoji, repeated letters, gibberish, empty reviews). The representation and settings of each task are chosen by 3-fold cross-validation on the training set, because the dev set has only 25 fake reviews. The final model is the same pipeline for both tasks: word 1-2 gram and character 1-5 gram TF-IDF, 10 hand-crafted signals and the star rating, with a linear SVM (C = 0.3), trained separately on the labels of each task. Both models are compared with a majority-class baseline and with the five deep learning models of the original paper (TextCNN, LSTM, GRU, PhoBERT, BERT4News) using macro F1 on the official test set.",
      dataset: {
        name: "UIT-ViSpamReviews v1",
        url: "https://github.com/sonlam1102/vispamdetection",
        samples: "19,870 reviews (official split: 14,306 train / 1,590 dev / 3,974 test)",
        features: "4 columns: Rating (1-5 stars), Comment (review text), Label (task 1), SpamLabel (task 2)",
        description: "Vietnamese product reviews from major e-commerce platforms, labelled by three trained annotators (Cohen's kappa 0.72 for task 1, 0.68 for task 2). Van Dinh, Luu and Nguyen, ACIIDS 2022; CC BY-NC 4.0."
      },
      owner: "Tô Anh Phát",
      status: "in-progress",
      links: { notebook: "notebooks/text.ipynb", report: "reports/text-report.pdf", video: null },
      results: [
        { model: "Baseline (always NO-SPAM), task 1", metric: "Macro F1 (test)", value: "41.9" },
        { model: "Word + char TF-IDF + signals + Linear SVM, task 1", metric: "Macro F1 (test)", value: "85.4" },
        { model: "BERT4News (paper), task 1", metric: "Macro F1 (test)", value: "86.2" },
        { model: "PhoBERT (paper), task 1", metric: "Macro F1 (test)", value: "86.9" },
        { model: "Word + char TF-IDF + signals + Linear SVM, task 2", metric: "Macro F1 (test)", value: "76.3" },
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
      problem: "Time series regression: forecast traffic_volume one hour ahead. Data is split into train/validation/test chronologically (no shuffling); Scikit-learn models using lag features, rolling means, hour/weekday/holiday flags and the previous hour's weather are compared with naive baselines, a linear model with an hour-of-week encoding and a SARIMAX model with weekly Fourier terms, using MAE (with block-bootstrap confidence intervals) and a 1–24 h horizon experiment.",
      dataset: {
        name: "Metro Interstate Traffic Volume",
        url: "https://www.kaggle.com/datasets/pooriamst/metro-interstate-traffic-volume",
        samples: "48,204 hourly records (Oct 2012 – Sep 2018)",
        features: "9 columns: date_time, traffic_volume (target), holiday, temp, rain_1h, snow_1h, clouds_all, weather_main, weather_description",
        description: "Westbound I-94 traffic volume from MnDOT ATR station 301, with hourly weather and holiday information (CC BY 4.0, originally from the UCI Machine Learning Repository). The data contains duplicated and missing hours, which makes it suitable for practising reindexing, causal gap filling, outlier detection and categorical encoding."
      },
      owner: "Trương Thanh Minh",
      status: "in-progress",
      links: { notebook: "notebooks/timeseries.ipynb", report: "reports/timeseries-report.pdf", video: "https://youtu.be/BEAFFN4C_YE" },
      results: [
        { model: "HistGradientBoosting (tuned), final", metric: "Test MAE (vehicles/hour)", value: "130.8" },
        { model: "HistGradientBoosting (tuned), final", metric: "Test skill vs same hour last week (MAE)", value: "+49.2%" },
        { model: "Seasonal naive (same hour last week)", metric: "Test MAE (vehicles/hour)", value: "257.2" },
        { model: "HistGradientBoosting, 24 h ahead", metric: "Test MAE (vehicles/hour)", value: "173.8" },
        { model: "SARIMAX(1,0,0) + weekly Fourier K=63", metric: "Validation MAE (vehicles/hour)", value: "206.3" }
      ]
    }
  ]
};
